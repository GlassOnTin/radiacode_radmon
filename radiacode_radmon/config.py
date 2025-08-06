# config.py
import argparse

class Config:
    def __init__(self, args):
        self.bluetooth_mac = args.bluetooth_mac
        self.listen_host = args.listen_host
        self.listen_port = args.listen_port
        self.radmon_user = args.radmon_user
        self.radmon_password = args.radmon_password

    @classmethod
    def from_args(cls, parser):
        parser.add_argument('--bluetooth-mac', type=str, help='Bluetooth MAC address of RadiaCode device')
        parser.add_argument('--listen-host', type=str, default='0.0.0.0', help='Listen host for webserver')
        parser.add_argument('--listen-port', type=int, default=8102, help='Listen port for webserver')
        parser.add_argument('--radmon-user', type=str, required=True, help='Radmon username')
        parser.add_argument('--radmon-password', type=str, required=True, help='Radmon password')
        return cls(parser.parse_args())
