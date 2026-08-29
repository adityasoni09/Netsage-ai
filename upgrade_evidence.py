import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "netsage_case_dataset_v1.csv"
)

OUTPUT_FILE = (
    BASE_DIR
    / "data"
    / "netsage_case_dataset_v2.csv"
)


df = pd.read_csv(INPUT_FILE)


evidence_updates = {

    "NS-PT-04": """
SOURCE: Simulated Cisco-style lab evidence

R1#show ip interface brief

Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     192.168.10.1    YES manual administratively down down
GigabitEthernet0/1     10.0.0.1        YES manual up                    up
""",

    "NS-PT-09": """
SOURCE: Simulated Cisco-style lab evidence

SW1#show interfaces trunk

Port        Mode       Encapsulation Status      Native vlan
Fa0/24      on         802.1q        trunking    99

SW2#show interfaces trunk

Port        Mode       Encapsulation Status      Native vlan
Fa0/24      on         802.1q        trunking    1

%CDP-4-NATIVE_VLAN_MISMATCH:
Native VLAN mismatch discovered on FastEthernet0/24.
""",

    "NS-PT-13": """
SOURCE: Simulated Cisco-style lab evidence

R1#show ip route

C    192.168.10.0/24 is directly connected,
     GigabitEthernet0/0

C    10.0.12.0/30 is directly connected,
     GigabitEthernet0/1

192.168.30.0/24 is absent from the routing table.
""",

    "NS-PT-19": """
SOURCE: Simulated Cisco-style lab evidence

R1#show access-lists

Extended IP access list 110

10 deny tcp 192.168.10.0 0.0.0.255
   host 192.168.30.10 eq 80 (12 matches)

20 permit ip any any

R1#show running-config interface g0/1

interface GigabitEthernet0/1
 ip access-group 110 in
""",

    "NS-PT-30": """
SOURCE: Simulated Cisco-style lab evidence

SW1#show port-security interface fa0/5

Port Security              : Enabled
Port Status                : Secure-shutdown
Violation Mode             : Shutdown
Maximum MAC Addresses      : 1
Total MAC Addresses        : 1
Security Violation Count   : 1

SW1#show interfaces status

Port     Status
Fa0/5    err-disabled
"""
}


for case_id, evidence in evidence_updates.items():

    mask = df["case_id"] == case_id

    if mask.any():

        df.loc[
            mask,
            "evidence"
        ] = evidence.strip()

        print(f"Updated: {case_id}")

    else:

        print(f"WARNING: {case_id} not found")


df.to_csv(
    OUTPUT_FILE,
    index=False
)


print()
print("=" * 60)
print("NetSage evidence upgrade complete")
print("=" * 60)

print(f"Input : {INPUT_FILE}")
print(f"Output: {OUTPUT_FILE}")

print(
    f"Total cases: {len(df)}"
)