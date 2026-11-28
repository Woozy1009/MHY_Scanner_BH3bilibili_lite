#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
米哈游 SDK 模块 - v1.3
扫码确认逻辑对齐上游 C++ 版，修复打包版 OA 串获取问题
"""

import hashlib
import hmac
import json
import os
import time
import requests

from network import sendGet, sendPost, sendGetRaw

# API 常量
API_BASE = 'https://api-sdk.mihoyo.com/bh3_cn/combo'
VERIFY_URL = f'{API_BASE}/granter/login/v2/login'
SCAN_URL = f'{API_BASE}/panda/qrcode/scan'
CONFIRM_URL = f'{API_BASE}/panda/qrcode/confirm'

# 签名密钥
SIGN_KEY = '0ebc517adb1b62c6b408df153331f9aa'

# 请求模板
VERIFY_BODY_TEMPLATE = {
    "device": "0000000000000000",
    "app_id": "1",
    "channel_id": "14",
    "data": {},
    "sign": ""
}

VERIFY_DATA_TEMPLATE = {
    "uid": 1,
    "access_key": "590"
}

SCAN_CHECK_TEMPLATE = {
    "app_id": "1",
    "device": "0000000000000000",
    "ticket": "",
    "ts": 0,
    "sign": ""
}

SCAN_RESULT_TEMPLATE = {
    "device": "0000000000000000",
    "app_id": 1,
    "ts": 0,
    "ticket": "",
    "payload": {},
    "sign": ""
}

SCAN_PAYLOAD_TEMPLATE = {
    "raw": "",
    "proto": "Combo",
    "ext": ""
}

SCAN_RAW_TEMPLATE = {
    "heartbeat": False,
    "open_id": "",
    "device_id": "0000000000000000",
    "app_id": "1",
    "channel_id": "14",
    "combo_token": "",
    "asterisk_name": "崩坏3桌面扫码器用户",
    "combo_id": "",
    "account_type": "2"
}

SCAN_EXT_TEMPLATE = {
    "data": {}
}

SCAN_DATA_TEMPLATE = {
    "accountType": "2",
    "accountID": "",
    "accountToken": "",
    "dispatch": {}
}

# 缓存
_local_dispatch = {}


def bh3Sign(data):
    """生成 HMAC-SHA256 签名"""
    sign = hmac.new(SIGN_KEY.encode(), data.encode(), hashlib.sha256).hexdigest()
    return sign


def makeSign(data_dict):
    """为字典生成签名"""
    # 按键排序拼接参数
    param_parts = []
    for key in sorted(data_dict):
        if key == 'sign':
            continue
        value = data_dict[key]
        if isinstance(value, (dict, list)):
            value = json.dumps(value, separators=(',', ':'))
        param_parts.append(f"{key}={value}")
    param_str = '&'.join(param_parts)
    
    data_dict['sign'] = bh3Sign(param_str)
    return data_dict


async def getOAServer(config=None):
    """获取OA串 - 优先用传入 config 的 bh_oa，无外部请求
    (上游C++原版同构做法: OA串本地维护, 进扫码确认 ext.data.dispatch)"""
    global _local_dispatch
    if 'oa' in _local_dispatch:
        return _local_dispatch['oa']
    oa = ''
    if config and config.get('bh_oa'):
        oa = str(config['bh_oa'])
    if oa:
        _local_dispatch['oa'] = oa
        return oa
    print('配置中缺少 bh_oa 字段 - 请先运行 OA 取值命令')
    return ''


async def scanCheck(printLog, bh_info, ticket, config):
    """扫码检查，返回 (success: bool, message: str)"""
    check_data = SCAN_CHECK_TEMPLATE.copy()
    check_data['ticket'] = ticket
    check_data['ts'] = int(time.time())
    check_data = makeSign(check_data)
    post_body = json.dumps(check_data, separators=(',', ':')).replace(' ', '')
    
    feedback = await sendPost(SCAN_URL, post_body)
    if feedback.get('retcode', -1) != 0:
        printLog('请求错误！可能是二维码已过期')
        printLog(str(feedback))
        return False, '二维码已过期或无效'
    else:
        return await scanConfirm(printLog, bh_info, ticket, config)


BH3_V2_LOGIN_URL = 'https://api-sdk.mihoyo.com/bh3_cn/combo/granter/login/v2/login'


def _bh3Sign(body):
    param = ''
    for k in sorted(body.keys()):
        v = body[k]
        s = v if isinstance(v, str) else json.dumps(v, separators=(',', ':'))
        param += k + '=' + s + '&'
    param = param[:-1]
    return hmac.new(SIGN_KEY.encode('utf-8'), param.encode('utf-8'), hashlib.sha256).hexdigest()


def getBH3ExternalLoginInfo(printLog, uid, access_key):
    """上游移植: 每次扫码现场换取新凭证 (A1:网络重试3次 / A3:凭证拒绝友好提示)"""
    body_data = json.dumps({'access_key': access_key, 'uid': int(uid)}, separators=(',', ':'))
    body = {'app_id': 1, 'channel_id': 14, 'data': body_data, 'device': '0000000000000000'}
    body['sign'] = _bh3Sign(body)
    for attempt in range(1, 4):
        try:
            r = requests.post(BH3_V2_LOGIN_URL, json=body, headers={'Content-Type': 'application/json'}, timeout=10)
            j = r.json()
        except Exception as e:
            printLog('v2_login 第%d/3次网络异常: %s' % (attempt, e))
            if attempt < 3:
                time.sleep(2)
            continue
        if j.get('retcode', -1) == 0:
            d = j.get('data', {})
            printLog('v2_login 凭证交换成功(新凭证已就绪)')
            return d.get('open_id', ''), d.get('combo_token', ''), str(d.get('combo_id', ''))
        printLog('v2_login 服务器拒绝: ' + str(j))
        printLog('提示: 多为凭证过期, 请重新获取 bh_info 并更新 config.json 的 uid/access_key')
        return None
    printLog('v2_login 连续3次网络异常, 放弃本轮确认')
    return None


_exit_listener_started = False
_exit_cancel_evt = None


def _start_exit_listener():
    global _exit_listener_started, _exit_cancel_evt
    if _exit_listener_started:
        return
    import threading
    _exit_listener_started = True

    def _listen():
        global _exit_cancel_evt
        while True:
            try:
                input()
            except Exception:
                return
            if _exit_cancel_evt is not None:
                _exit_cancel_evt.set()

    threading.Thread(target=_listen, daemon=True).start()



async def scanConfirm(printLog, bhinfoR, ticket, config):
    """扫码确认 - 逐行对齐上游C++ MHY_Scanner::scanConfirm
    返回: (success: bool, message: str)"""
    uid = str(config.get('uid', ''))
    access_key = config.get('access_key', '')
    info = getBH3ExternalLoginInfo(printLog, uid, access_key)
    if info is None:
        printLog('无法获取登录凭证, 确认中止')
        return False, '无法获取登录凭证'
    open_id, combo_token, combo_id = info
    # raw 九字段全对齐, asterisk_name 用B站用户名
    scan_raw = {
        'heartbeat': False,
        'open_id': open_id,
        'device_id': '0000000000000000',
        'app_id': '1',
        'channel_id': '14',
        'combo_token': combo_token,
        'asterisk_name': config.get('uname', ''),
        'combo_id': combo_id,
        'account_type': '2',
    }
    # ext: data 是对象(上游nlohmann嵌套对象, 不是双重编码)
    scan_data = {
        'accountType': '2',
        'accountID': '',
        'c': open_id,
        'accountToken': combo_token,
        'dispatch': await getOAServer(config),
    }
    scan_ext = {'data': scan_data}
    printLog('dispatch 获取完成, 长度: %s' % len(str(scan_data['dispatch'])))
    # postBody 无sign字段, sort_keys模拟nlohmann键序
    post_body = {
        'device': '0000000000000000',
        'app_id': 1,
        'ts': int(time.time()),
        'ticket': ticket,
        'payload': {
            'proto': 'Combo',
            'raw': json.dumps(scan_raw, separators=(',', ':'), sort_keys=True),
            'ext': json.dumps(scan_ext, separators=(',', ':'), sort_keys=True),
        },
    }
    body_text = json.dumps(post_body, separators=(',', ':'), sort_keys=True)
    feedback = await sendPost(CONFIRM_URL, body_text)
    if feedback.get('retcode', -1) == 0:
        printLog('扫码成功！')
        if config.get('auto_close', False):
            printLog('已启用自动退出')
            printLog('3秒后将自动关闭, 按回车可取消...')
            global _exit_cancel_evt
            import threading
            _exit_cancel_evt = threading.Event()
            _start_exit_listener()
            if not _exit_cancel_evt.wait(3):
                os._exit(0)
            printLog('已取消自动退出, 扫码器继续运行')
            _exit_cancel_evt = None
        return True, '扫码成功'
    else:
        printLog('扫码失败! 服务器返回如下')
        printLog(str(feedback))
        printLog('发送内容前600字符: ' + body_text[:600])
        return False, str(feedback)


async def verify(uid, access_key):
    """验证 B 站登录信息"""
    print(f'verify with uid={uid}')
    verify_data = VERIFY_DATA_TEMPLATE.copy()
    verify_data['uid'] = uid
    verify_data['access_key'] = access_key
    
    body = VERIFY_BODY_TEMPLATE.copy()
    body['data'] = json.dumps(verify_data, separators=(',', ':'))
    body = makeSign(body)
    
    feedback = await sendPost(VERIFY_URL, json.dumps(body, separators=(',', ':')).replace(' ', ''))
    return feedback