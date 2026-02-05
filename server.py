import psutil
import platform
import socket
from mcp.server.fastmcp import FastMCP

# 1. 创建 FastMCP 实例
mcp = FastMCP("SystemMonitor")

# 2. 定义一个 Tool：获取系统统计信息
@mcp.tool()
def get_system_stats() -> str:
    """获取当前计算机的 CPU 和内存使用率。"""
    cpu_usage = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    
    return (
        f"当前系统状态:\n"
        f"- CPU 使用率: {cpu_usage}%\n"
        f"- 内存使用率: {memory.percent}% (已用: {memory.used // (1024**2)}MB)"
    )

# 3. 定义一个 Tool：获取硬件信息
@mcp.tool()
def get_hardware_info() -> str:
    """获取计算机的详细硬件信息，包括 CPU、内存、磁盘、网络等。"""
    
    # 系统信息
    uname = platform.uname()
    system_info = (
        f"【系统信息】\n"
        f"  操作系统: {uname.system} {uname.release}\n"
        f"  系统版本: {uname.version}\n"
        f"  计算机名: {uname.node}\n"
        f"  处理器架构: {uname.machine}\n"
    )
    
    # CPU 信息
    cpu_freq = psutil.cpu_freq()
    cpu_info = (
        f"\n【CPU 信息】\n"
        f"  处理器: {platform.processor() or uname.processor}\n"
        f"  物理核心数: {psutil.cpu_count(logical=False)}\n"
        f"  逻辑核心数: {psutil.cpu_count(logical=True)}\n"
    )
    if cpu_freq:
        cpu_info += (
            f"  当前频率: {cpu_freq.current:.0f} MHz\n"
            f"  最大频率: {cpu_freq.max:.0f} MHz\n"
        )
    
    # 内存信息
    memory = psutil.virtual_memory()
    swap = psutil.swap_memory()
    memory_info = (
        f"\n【内存信息】\n"
        f"  物理内存总量: {memory.total // (1024**3):.1f} GB\n"
        f"  已用内存: {memory.used // (1024**3):.1f} GB ({memory.percent}%)\n"
        f"  可用内存: {memory.available // (1024**3):.1f} GB\n"
        f"  交换分区总量: {swap.total // (1024**3):.1f} GB\n"
        f"  交换分区已用: {swap.used // (1024**3):.1f} GB ({swap.percent}%)\n"
    )
    
    # 磁盘信息
    disk_info = "\n【磁盘信息】\n"
    partitions = psutil.disk_partitions()
    for partition in partitions:
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            disk_info += (
                f"  {partition.device}\n"
                f"    挂载点: {partition.mountpoint}\n"
                f"    文件系统: {partition.fstype}\n"
                f"    总容量: {usage.total // (1024**3):.1f} GB\n"
                f"    已用: {usage.used // (1024**3):.1f} GB ({usage.percent}%)\n"
                f"    可用: {usage.free // (1024**3):.1f} GB\n"
            )
        except PermissionError:
            continue
    
    # 网络信息
    network_info = "\n【网络信息】\n"
    try:
        hostname = socket.gethostname()
        ip_address = socket.gethostbyname(hostname)
        network_info += f"  主机名: {hostname}\n"
        network_info += f"  本地IP: {ip_address}\n"
    except:
        pass
    
    interfaces = psutil.net_if_addrs()
    for iface_name, iface_addrs in interfaces.items():
        for addr in iface_addrs:
            if addr.family == socket.AF_INET:
                network_info += f"  {iface_name}: {addr.address}\n"
                break
    
    return system_info + cpu_info + memory_info + disk_info + network_info

# 4. 定义一个 Resource：让 AI 读取特定的"文档"内容
@mcp.resource("system://info")
def get_system_info() -> str:
    """返回静态系统配置信息。"""
    return f"操作系统: {psutil.users()[0].name if psutil.users() else 'Unknown'}"

if __name__ == "__main__":
    mcp.run()
