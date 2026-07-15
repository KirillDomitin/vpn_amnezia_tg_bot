from dataclasses import dataclass


@dataclass
class ObfuscationParams:
    """Параметры обфускации AmneziaWG."""

    jc: int
    jmin: int
    jmax: int
    s1: int
    s2: int
    s3: int
    s4: int
    h1: str
    h2: str
    h3: str
    h4: str
    i1: str
    i2: str
    i3: str
    i4: str
    i5: str


@dataclass
class VPNServer:
    """VPN-сервер AmneziaWG."""

    id: int
    name: str
    host: str
    port: int
    public_key: str
    subnet: str
    interface_name: str
    container_name: str
    ssh_port: int
    ssh_user: str
    ssh_key_path: str
    obfuscation: ObfuscationParams
    is_active: bool
