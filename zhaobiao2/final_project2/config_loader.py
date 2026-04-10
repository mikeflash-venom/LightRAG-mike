"""
配置文件读取模块
从 config.txt 文件中读取 OpenAI API 配置，或从客户端参数动态设置
"""

import os
import threading
from pathlib import Path

# 使用线程局部存储来存储每个请求的配置
_thread_local = threading.local()


def load_config():
    """
    从 config.txt 文件中加载配置
    
    Returns:
        dict: 包含 api_key 和 base_url 的字典
    
    Raises:
        FileNotFoundError: 如果配置文件不存在
        ValueError: 如果配置文件格式不正确
    """
    # 获取当前文件所在目录
    current_dir = Path(__file__).parent
    config_file = current_dir / "config.txt"
    
    if not config_file.exists():
        raise FileNotFoundError(f"配置文件不存在: {config_file}")
    
    config = {}
    
    with open(config_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            # 跳过空行和注释行
            if not line or line.startswith('#'):
                continue
            
            # 解析 key=value 格式
            if '=' in line:
                key, value = line.split('=', 1)
                config[key.strip()] = value.strip()
    
    # 验证必需字段
    required_keys = ['api_key', 'base_url']
    for key in required_keys:
        if key not in config:
            raise ValueError(f"配置文件中缺少必需的字段: {key}")
    
    return config


def set_request_config(api_key=None, base_url=None):
    """
    设置当前请求的 API 配置（线程局部存储）
    
    Args:
        api_key (str, optional): API key
        base_url (str, optional): Base URL
    """
    if api_key or base_url:
        _thread_local.api_key = api_key
        _thread_local.base_url = base_url


def get_openai_client(api_key=None, base_url=None):
    """
    获取配置好的 OpenAI 客户端实例
    
    Args:
        api_key (str, optional): 如果提供，则使用此 API key，否则从配置文件或线程局部存储读取
        base_url (str, optional): 如果提供，则使用此 base_url，否则从配置文件或线程局部存储读取
    
    Returns:
        OpenAI: 配置好的 OpenAI 客户端
    """
    from openai import OpenAI
    
    # 优先使用函数参数
    if api_key and base_url:
        return OpenAI(api_key=api_key, base_url=base_url)
    
    # 其次尝试从线程局部存储读取
    thread_api_key = getattr(_thread_local, 'api_key', None)
    thread_base_url = getattr(_thread_local, 'base_url', None)
    
    if thread_api_key or thread_base_url:
        # 从配置文件读取默认值
        config = load_config()
        final_api_key = api_key or thread_api_key or config['api_key']
        final_base_url = base_url or thread_base_url or config['base_url']
        return OpenAI(api_key=final_api_key, base_url=final_base_url)
    
    # 最后从配置文件读取
    config = load_config()
    final_api_key = api_key or config['api_key']
    final_base_url = base_url or config['base_url']
    return OpenAI(api_key=final_api_key, base_url=final_base_url)


# 为了向后兼容，提供一个全局客户端实例
_client = None


def get_client():
    """
    获取全局 OpenAI 客户端实例（单例模式）
    
    Returns:
        OpenAI: 配置好的 OpenAI 客户端
    """
    global _client
    if _client is None:
        _client = get_openai_client()
    return _client

