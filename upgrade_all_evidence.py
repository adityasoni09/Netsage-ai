import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "data" / "netsage_case_dataset_v2.csv"
OUTPUT_FILE = BASE_DIR / "data" / "netsage_case_dataset_v3.csv"

df = pd.read_csv(INPUT_FILE)

evidence_updates = {

    "NS-PT-01": """
SOURCE: Simulated Cisco-style lab evidence

PC1> ipconfig

IPv4 Address............. 192.168.10.20
Subnet Mask.............. 255.255.255.0
Default Gateway.......... 192.168.10.254

R1#show ip interface brief

Interface              IP-Address      OK? Method Status     Protocol
GigabitEthernet0/0     192.168.10.1    YES manual up         up
""",

    "NS-PT-02": """
SOURCE: Simulated Cisco-style lab evidence

PC1> ipconfig

IPv4 Address............. 192.168.10.20
Subnet Mask.............. 255.255.0.0
Default Gateway.......... 192.168.10.1

R1#show ip interface brief

GigabitEthernet0/0     192.168.10.1    YES manual up up

Network design:
192.168.10.0/24
""",

    "NS-PT-03": """
SOURCE: Simulated Cisco-style lab evidence

PC1> ipconfig

IPv4 Address............. 192.168.20.25
Subnet Mask.............. 255.255.255.0
Default Gateway.......... 192.168.10.1

R1#show ip interface brief

GigabitEthernet0/0     192.168.10.1    YES manual up up

Assigned LAN:
192.168.10.0/24
""",

    "NS-PT-05": """
SOURCE: Simulated Cisco-style lab evidence

SW1#show vlan brief

VLAN Name       Status    Ports
10   USERS      active    Fa0/1
20   SERVERS    active    Fa0/2

SW1#show interfaces fa0/1 switchport

Administrative Mode: static access
Operational Mode: static access
Access Mode VLAN: 20 (SERVERS)

Topology note:
Fa0/1 connects to a host assigned to VLAN 10.
""",

    "NS-PT-06": """
SOURCE: Simulated Cisco-style lab evidence

SW2#show vlan brief

VLAN Name       Status    Ports
1    default    active
10   USERS      active    Fa0/1
30   SERVERS    active    Fa0/3

Topology note:
VLAN 20 is required for connected users.
""",

    "NS-PT-07": """
SOURCE: Simulated Cisco-style lab evidence

SW1#show interfaces fa0/24 switchport

Administrative Mode: static access
Operational Mode: static access
Access Mode VLAN: 1

SW1#show interfaces trunk

Port        Mode        Encapsulation    Status
<no entries>

Topology note:
Fa0/24 connects SW1 to SW2 and should carry multiple VLANs.
""",

    "NS-PT-08": """
SOURCE: Simulated Cisco-style lab evidence

SW1#show interfaces trunk

Port        Mode       Encapsulation Status      Native vlan
Fa0/24      on         802.1q        trunking    1

Port        Vlans allowed on trunk
Fa0/24      10,20

Topology note:
VLAN 30 must traverse Fa0/24.
""",

    "NS-PT-10": """
SOURCE: Simulated Cisco-style lab evidence

R1#show running-config | section dhcp

ip dhcp pool USERS
 network 192.168.20.0 255.255.255.0
 default-router 192.168.20.1

R1#show ip interface brief

GigabitEthernet0/0     192.168.10.1    YES manual up up

Client LAN:
192.168.10.0/24

PC1> ipconfig

IPv4 Address............. 0.0.0.0
""",

    "NS-PT-11": """
SOURCE: Simulated Cisco-style lab evidence

R1#show running-config | section dhcp

ip dhcp pool USERS
 network 192.168.10.0 255.255.255.0
 default-router 192.168.10.1

No ip dhcp excluded-address entry is configured.

PC2> ipconfig

IPv4 Address............. 192.168.10.1
""",

    "NS-PT-12": """
SOURCE: Simulated Cisco-style lab evidence

R1#show running-config interface g0/0.20

interface GigabitEthernet0/0.20
 encapsulation dot1Q 20
 ip address 192.168.20.1 255.255.255.0

DHCP Server:
10.10.10.10

No ip helper-address configured on the VLAN 20 gateway interface.
""",

    "NS-PT-14": """
SOURCE: Simulated Cisco-style lab evidence

R1#show ip route 192.168.30.0

Routing entry for 192.168.30.0/24
  Known via "static"
  * 10.0.23.2

R1#show cdp neighbors

Device ID    Local Intrfce    Port ID
R2           Gi0/1            Gi0/0

R1#show ip interface brief

GigabitEthernet0/1     10.0.12.1    YES manual up up

R2 directly connected address:
10.0.12.2
""",

    "NS-PT-15": """
SOURCE: Simulated Cisco-style lab evidence

R1#show ip route

Gateway of last resort is not set

C    192.168.10.0/24 is directly connected, GigabitEthernet0/0
C    10.0.0.0/30 is directly connected, GigabitEthernet0/1
""",

    "NS-PT-16": """
SOURCE: Simulated Cisco-style lab evidence

R1#show ip ospf interface g0/0

GigabitEthernet0/0 is up, line protocol is up
Internet Address 10.0.12.1/30, Area 0

R2#show ip ospf interface g0/0

GigabitEthernet0/0 is up, line protocol is up
Internet Address 10.0.12.2/30, Area 1

R1#show ip ospf neighbor

Neighbor ID     Pri   State
<no neighbors>
""",

    "NS-PT-17": """
SOURCE: Simulated Cisco-style lab evidence

R1#show ip protocols

Routing Protocol is "ospf 1"

Routing for Networks:
192.168.10.0 0.0.0.255 area 0

R1#show ip interface brief

GigabitEthernet0/1     10.0.12.1    YES manual up up

Topology note:
10.0.12.0/30 is the router transit link.
""",

    "NS-PT-18": """
SOURCE: Simulated Cisco-style lab evidence

R1#show ip protocols

Routing Protocol is "ospf 1"

Passive Interface(s):
GigabitEthernet0/1

R1#show ip ospf neighbor

Neighbor ID     Pri   State
<no neighbors>

Topology note:
GigabitEthernet0/1 is the R1-to-R2 transit interface.
""",

    "NS-PT-20": """
SOURCE: Simulated Cisco-style lab evidence

R1#show running-config interface g0/1

interface GigabitEthernet0/1
 ip access-group 110 in

R1#show access-lists

Extended IP access list 110
10 deny ip 192.168.10.0 0.0.0.255 any
20 permit ip any any

Topology note:
ACL 110 was intended for traffic entering GigabitEthernet0/0.
""",

    "NS-PT-21": """
SOURCE: Simulated Cisco-style lab evidence

R1#show running-config interface g0/0

interface GigabitEthernet0/0
 ip address 192.168.10.1 255.255.255.0
 ip nat outside

R1#show running-config interface g0/1

interface GigabitEthernet0/1
 ip address 203.0.113.2 255.255.255.252
 ip nat inside

Topology note:
G0/0 faces the internal LAN.
G0/1 faces the ISP.

R1#show ip nat translations

<no translations>
""",

    "NS-PT-22": """
SOURCE: Simulated Cisco-style lab evidence

R1#show access-lists 1

Standard IP access list 1
10 permit 192.168.20.0 0.0.0.255

R1#show running-config | include ip nat

ip nat inside source list 1 interface GigabitEthernet0/1 overload

Inside LAN:
192.168.10.0/24

R1#show ip nat translations

<no translations for 192.168.10.0/24>
""",

    "NS-PT-23": """
SOURCE: Simulated Cisco-style lab evidence

R1#show running-config | include ip nat

ip nat inside source list 1 interface GigabitEthernet0/1

R1#show access-lists 1

Standard IP access list 1
10 permit 192.168.10.0 0.0.0.255

Topology note:
Multiple inside hosts must share one public interface address.
""",

    "NS-PT-24": """
SOURCE: Simulated Cisco-style lab evidence

PC1> ipconfig /all

IPv4 Address............. 192.168.10.20
Default Gateway.......... 192.168.10.1
DNS Servers.............. 192.168.99.99

PC1> nslookup server.local

DNS request timed out.
Server: 192.168.99.99
*** Request to 192.168.99.99 timed-out
""",

    "NS-PT-25": """
SOURCE: Simulated Cisco-style lab evidence

SW1#show interfaces status

Port      Status       Vlan
Fa0/1     disabled     10
Fa0/2     connected    10

SW1#show interfaces fa0/1

FastEthernet0/1 is administratively down, line protocol is down
""",

    "NS-PT-26": """
SOURCE: Simulated Cisco-style lab evidence

SW1#show interfaces g0/1

GigabitEthernet0/1 is up, line protocol is up
Full-duplex, 1000Mb/s
125 input errors
97 CRC
21 late collisions

R1#show interfaces g0/0

GigabitEthernet0/0 is up, line protocol is up
Half-duplex, 100Mb/s
""",

    "NS-PT-27": """
SOURCE: Simulated Cisco-style lab evidence

SW1#show spanning-tree

Root ID
Priority    32768
Address     00AA.BBCC.DDEE

Bridge ID
Priority    32769
Address     00AA.BBCC.FFFF

Topology design:
SW1 should be the root bridge.
""",

    "NS-PT-28": """
SOURCE: Simulated Cisco-style lab evidence

SW1#show etherchannel summary

Group  Port-channel  Protocol    Ports
1      Po1(SU)       LACP        Fa0/1(P) Fa0/2(s)

Legend:
P = bundled in port-channel
s = suspended

SW2#show etherchannel summary

1      Po1(SU)       LACP        Fa0/1(P) Fa0/2(P)
""",

    "NS-PT-29": """
SOURCE: Simulated Cisco-style lab evidence

PC1> ipconfig

IPv6 Address............. 2001:db8:10::20/64
Default Gateway.......... <none>

R1#show ipv6 route

C   2001:DB8:10::/64
    via GigabitEthernet0/0

No IPv6 default route is present.
""",

    "NS-PT-31": """
SOURCE: Simulated Cisco-style lab evidence

SW1#show vlan brief

10   USERS      active    Fa0/1
20   SERVERS    active    Fa0/2

R1#show ip interface brief

GigabitEthernet0/0.10    192.168.10.1   YES manual up up

No Layer 3 interface, SVI, or router subinterface exists for VLAN 20.
""",

    "NS-PT-32": """
SOURCE: Simulated Cisco-style lab evidence

SW1#show interfaces trunk

Port      Status     Vlans allowed
Fa0/24    trunking   10,20

R1#show running-config interface g0/0.20

interface GigabitEthernet0/0.20
 encapsulation dot1Q 30
 ip address 192.168.20.1 255.255.255.0

Topology note:
This subinterface is intended to serve VLAN 20.
""",

    "NS-PT-33": """
SOURCE: Simulated Cisco-style lab evidence

SW1#show interfaces trunk

Fa0/24    trunking    native vlan 99

SW2#show interfaces trunk

Fa0/24    trunking    native vlan 1

%CDP-4-NATIVE_VLAN_MISMATCH:
Native VLAN mismatch discovered on FastEthernet0/24.
""",

    "NS-PT-34": """
SOURCE: Simulated Cisco-style lab evidence

PC1> ipconfig

IPv4 Address............. 192.168.10.20

PC2> ipconfig

IPv4 Address............. 192.168.10.20

R1#show ip arp

Internet 192.168.10.20  0  00AA.BBCC.1111  ARPA
Internet 192.168.10.20  0  00AA.BBCC.2222  ARPA

The same IPv4 address is associated with two different MAC addresses.
"""
}

print("=" * 65)
print("NETSAGE — FULL EVIDENCE UPGRADE")
print("=" * 65)

updated = 0

for case_id, evidence in evidence_updates.items():

    mask = df["case_id"] == case_id

    if mask.any():
        df.loc[mask, "evidence"] = evidence.strip()
        updated += 1
        print(f"Updated: {case_id}")
    else:
        print(f"WARNING: {case_id} not found")

df.to_csv(OUTPUT_FILE, index=False)

print()
print("=" * 65)
print("Evidence upgrade complete")
print("=" * 65)
print(f"Cases upgraded this run : {updated}")
print(f"Total dataset cases     : {len(df)}")
print(f"Output file             : {OUTPUT_FILE}")