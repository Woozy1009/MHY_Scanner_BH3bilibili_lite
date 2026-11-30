#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网络请求模块 - 避免循环导入
"""

import asyncio
import time
import requests


MAX_RETRIES = 3


async def sendPost(target, data, noReturn=False, retry=0):
    session = requests.Session()
    session.trust_env = False
    try:
        res = session.post(url=target, data=data, timeout=10)
    except Exception as e:
        if retry < MAX_RETRIES:
            print(f"请求异常: {e}，3s后重试 ({retry + 1}/{MAX_RETRIES})...")
            await asyncio.sleep(3)
            return await sendPost(target, data, noReturn, retry + 1)
        print(f"请求失败，已达最大重试次数: {e}")
        raise
    if res is None:
        if retry < MAX_RETRIES:
            print(f"请求错误，正在重试 ({retry + 1}/{MAX_RETRIES})...")
            return await sendPost(target, data, noReturn, retry + 1)
        print("请求失败，已达最大重试次数")
        raise RuntimeError("Request returned None after max retries")
    if noReturn:
        return
    return res.json()


async def sendGet(target, default_ret=None, retry=0):
    session = requests.Session()
    session.trust_env = False
    try:
        res = session.get(url=target, timeout=10)
    except Exception as e:
        if retry < MAX_RETRIES:
            print(f"请求异常: {e}，3s后重试 ({retry + 1}/{MAX_RETRIES})...")
            await asyncio.sleep(3)
            return await sendGet(target, default_ret, retry + 1)
        if default_ret is not None:
            return default_ret
        raise
    if res is None:
        if retry < MAX_RETRIES:
            print(f"请求错误，正在重试 ({retry + 1}/{MAX_RETRIES})...")
            return await sendGet(target, default_ret, retry + 1)
        if default_ret is not None:
            return default_ret
        raise RuntimeError("Request returned None after max retries")
    return res.json()


async def sendGetRaw(target, default_ret=None, retry=0):
    session = requests.Session()
    session.trust_env = False
    try:
        res = session.get(url=target, timeout=10)
    except Exception as e:
        if retry < MAX_RETRIES:
            print(f"请求异常: {e}，3s后重试 ({retry + 1}/{MAX_RETRIES})...")
            await asyncio.sleep(3)
            return await sendGetRaw(target, default_ret, retry + 1)
        if default_ret is not None:
            return default_ret
        raise
    if res is None:
        if retry < MAX_RETRIES:
            print(f"请求错误，正在重试 ({retry + 1}/{MAX_RETRIES})...")
            return await sendGetRaw(target, default_ret, retry + 1)
        if default_ret is not None:
            return default_ret
        raise RuntimeError("Request returned None after max retries")
    return res.text


async def sendBiliPost(url, data, retry=0):
    header = {
        "User-Agent": "Mozilla/5.0 BSGameSDK",
        "Content-Type": "application/x-www-form-urlencoded",
        "Host": "line1-sdk-center-login-sh.biligame.net"
    }
    session = requests.Session()
    session.trust_env = False
    try:
        res = session.post(url=url, data=data, headers=header, timeout=10)
    except Exception as e:
        if retry < MAX_RETRIES:
            print(f"B站请求异常: {e}，3s后重试 ({retry + 1}/{MAX_RETRIES})...")
            await asyncio.sleep(3)
            return await sendBiliPost(url, data, retry + 1)
        raise
    if res is None:
        if retry < MAX_RETRIES:
            print(f"请求错误，正在重试 ({retry + 1}/{MAX_RETRIES})...")
            return await sendBiliPost(url, data, retry + 1)
        raise RuntimeError("Request returned None after max retries")
    print(res.json())
    return res.json()