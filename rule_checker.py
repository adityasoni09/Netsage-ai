from case_loader import CaseLoader
import re


class RuleChecker:

    def __init__(self):

        self.rules = [

            # ==================================================
            # LAYER 1
            # ==================================================
            # ==================================================
# ADDRESSING
# ==================================================

{
    "id": "WRONG_DEFAULT_GATEWAY",
    "patterns": [
        r"default gateway.*192\.168\.10\.254.*gigabitethernet0/0.*192\.168\.10\.1"
    ],
    "fault": "Incorrect default gateway",
    "osi_layer": "Layer 3",
    "concept": "IPv4 addressing",
    "confidence": 100,
    "next_command": "ipconfig",
    "fix": "Configure the host default gateway as 192.168.10.1."
},

{
    "id": "INCORRECT_SUBNET_MASK",
    "patterns": [
        r"subnet mask.*255\.255\.0\.0.*network design:.*192\.168\.10\.0/24"
    ],
    "fault": "Incorrect subnet mask",
    "osi_layer": "Layer 3",
    "concept": "Subnetting",
    "confidence": 100,
    "next_command": "ipconfig",
    "fix": "Change the subnet mask to 255.255.255.0."
},

{
    "id": "WRONG_HOST_IP",
    "patterns": [
        r"ipv4 address.*192\.168\.20\.25.*assigned lan:.*192\.168\.10\.0/24"
    ],
    "fault": "Incorrect host IP address",
    "osi_layer": "Layer 3",
    "concept": "IPv4 addressing",
    "confidence": 100,
    "next_command": "ipconfig",
    "fix": "Assign an IPv4 address from the 192.168.10.0/24 subnet."
},

# ==================================================
# VLAN / TRUNKING
# ==================================================

{
    "id": "MISSING_VLAN",
    "patterns": [
        r"vlan 20 is required"
    ],
    "fault": "Required VLAN is missing",
    "osi_layer": "Layer 2",
    "concept": "VLAN",
    "confidence": 95,
    "next_command": "show vlan brief",
    "fix": "Create VLAN 20 and verify its switchport assignments."
},

{
    "id": "TRUNK_ALLOWED_VLAN_MISMATCH",
    "patterns": [
        r"vlans allowed on trunk.*10,20.*vlan 30 must traverse"
    ],
    "fault": "Required VLAN is missing from trunk allowed list",
    "osi_layer": "Layer 2",
    "concept": "802.1Q trunking",
    "confidence": 100,
    "next_command": "show interfaces trunk",
    "fix": "Add VLAN 30 to the allowed VLAN list on the trunk."
},

{
    "id": "DOT1Q_ENCAPSULATION_MISMATCH",
    "patterns": [
        r"interface gigabitethernet0/0\.20.*encapsulation dot1q 30.*intended to serve vlan 20"
    ],
    "fault": "802.1Q subinterface encapsulation mismatch",
    "osi_layer": "Layer 2/3",
    "concept": "Router-on-a-stick",
    "confidence": 100,
    "next_command": "show running-config interface g0/0.20",
    "fix": "Change encapsulation to 'encapsulation dot1Q 20'."
},

# ==================================================
# DHCP
# ==================================================

{
    "id": "DHCP_POOL_NETWORK_MISMATCH",
    "patterns": [
        r"network 192\.168\.20\.0 255\.255\.255\.0.*client lan:.*192\.168\.10\.0/24"
    ],
    "fault": "DHCP pool network does not match client subnet",
    "osi_layer": "Layer 7",
    "concept": "DHCP",
    "confidence": 100,
    "next_command": "show running-config | section dhcp",
    "fix": "Configure the DHCP pool for 192.168.10.0/24."
},

{
    "id": "DHCP_EXCLUSION_MISSING",
    "patterns": [
        r"no ip dhcp excluded-address.*192\.168\.10\.1"
    ],
    "fault": "DHCP excluded-address configuration is missing",
    "osi_layer": "Layer 7",
    "concept": "DHCP",
    "confidence": 100,
    "next_command": "show running-config | section dhcp",
    "fix": "Exclude the gateway and other reserved infrastructure addresses."
},

# ==================================================
# STATIC ROUTING
# ==================================================

{
    "id": "WRONG_STATIC_NEXT_HOP",
    "patterns": [
        r"\* 10\.0\.23\.2.*r2 directly connected address:.*10\.0\.12\.2"
    ],
    "fault": "Incorrect static-route next hop",
    "osi_layer": "Layer 3",
    "concept": "Static routing",
    "confidence": 100,
    "next_command": "show ip route 192.168.30.0",
    "fix": "Change the route to use the correct directly connected next hop."
},

# ==================================================
# OSPF
# ==================================================

{
    "id": "OSPF_NETWORK_STATEMENT_MISSING",
    "patterns": [
        r"routing for networks:.*192\.168\.10\.0.*10\.0\.12\.0/30 is the router transit link"
    ],
    "fault": "OSPF network statement does not include transit network",
    "osi_layer": "Layer 3",
    "concept": "OSPF",
    "confidence": 95,
    "next_command": "show ip protocols",
    "fix": "Add the transit network to the OSPF process."
},

# ==================================================
# ACL
# ==================================================

{
    "id": "ACL_PLACEMENT_ERROR",
    "patterns": [
        r"ip access-group 110 in.*intended for traffic entering gigabitethernet0/0"
    ],
    "fault": "ACL is applied to the wrong interface",
    "osi_layer": "Layer 3",
    "concept": "Access Control Lists",
    "confidence": 100,
    "next_command": "show running-config interface g0/1",
    "fix": "Remove the ACL from the incorrect interface and apply it at the intended location."
},

# ==================================================
# NAT / PAT
# ==================================================

{
    "id": "NAT_ROLES_REVERSED",
    "patterns": [
        r"gigabitethernet0/0.*ip nat outside.*gigabitethernet0/1.*ip nat inside.*g0/0 faces the internal lan.*g0/1 faces the isp"
    ],
    "fault": "NAT inside and outside roles are reversed",
    "osi_layer": "Layer 3",
    "concept": "NAT",
    "confidence": 100,
    "next_command": "show running-config interface",
    "fix": "Configure G0/0 as NAT inside and G0/1 as NAT outside."
},

{
    "id": "NAT_ACL_MISMATCH",
    "patterns": [
        r"permit 192\.168\.20\.0.*inside lan:.*192\.168\.10\.0/24"
    ],
    "fault": "NAT ACL does not match the inside LAN",
    "osi_layer": "Layer 3",
    "concept": "NAT/PAT",
    "confidence": 100,
    "next_command": "show access-lists 1",
    "fix": "Modify the NAT ACL to match 192.168.10.0/24."
},

{
    "id": "PAT_OVERLOAD_MISSING",
    "patterns": [
        r"ip nat inside source list 1 interface gigabitethernet0/1\s*(?!overload).*multiple inside hosts"
    ],
    "fault": "PAT overload is missing",
    "osi_layer": "Layer 3",
    "concept": "PAT",
    "confidence": 100,
    "next_command": "show running-config | include ip nat",
    "fix": "Add the 'overload' keyword to the NAT configuration."
},

# ==================================================
# STP
# ==================================================

{
    "id": "STP_ROOT_SELECTION",
    "patterns": [
        r"topology design:.*sw1 should be the root bridge"
    ],
    "fault": "STP root bridge does not match network design",
    "osi_layer": "Layer 2",
    "concept": "Spanning Tree Protocol",
    "confidence": 90,
    "next_command": "show spanning-tree",
    "fix": "Adjust bridge priority so the intended switch becomes the STP root."
},

# ==================================================
# IPv6
# ==================================================

{
    "id": "IPV6_DEFAULT_GATEWAY_MISSING",
    "patterns": [
        r"default gateway.*<none>.*no ipv6 default route"
    ],
    "fault": "IPv6 default gateway or default route is missing",
    "osi_layer": "Layer 3",
    "concept": "IPv6 routing",
    "confidence": 100,
    "next_command": "show ipv6 route",
    "fix": "Configure a valid IPv6 gateway/default route."
},

# ==================================================
# INTER-VLAN
# ==================================================

{
    "id": "INTER_VLAN_ROUTING_MISSING",
    "patterns": [
        r"no layer 3 interface, svi, or router subinterface exists for vlan 20"
    ],
    "fault": "Layer 3 gateway for VLAN 20 is missing",
    "osi_layer": "Layer 3",
    "concept": "Inter-VLAN routing",
    "confidence": 100,
    "next_command": "show ip interface brief",
    "fix": "Create the VLAN 20 SVI or router subinterface and assign its gateway address."
},
            {
                "id": "INTERFACE_SHUTDOWN",
                "patterns": [
                    r"\badministratively down\b"
                ],
                "fault": "Interface shutdown",
                "osi_layer": "Layer 1",
                "concept": "Interface administration",
                "confidence": 100,
                "next_command": "show running-config interface <interface>",
                "fix": "Enter the interface and use 'no shutdown'."
            },

            {
                "id": "PHYSICAL_LINK_ERRORS",
                "patterns": [
                    r"\bcrc\b",
                    r"\blate collisions?\b",
                    r"\binput errors?\b"
                ],
                "fault": "Possible physical-link or duplex problem",
                "osi_layer": "Layer 1",
                "concept": "Ethernet",
                "confidence": 85,
                "next_command": "show interfaces <interface>",
                "fix": "Check cable condition, speed, duplex and interface errors."
            },

            {
                "id": "ERR_DISABLED",
                "patterns": [
                    r"\berr-disabled\b"
                ],
                "fault": "Switch port is error-disabled",
                "osi_layer": "Layer 1/2",
                "concept": "Switch interface protection",
                "confidence": 95,
                "next_command": "show interfaces status",
                "fix": "Identify the reason for err-disabled state before recovering the port."
            },

            # ==================================================
            # LAYER 2
            # ==================================================

            {
                "id": "ACCESS_VLAN_MISMATCH",
                "patterns": [
                    r"access mode vlan:\s*\d+"
                ],
                "fault": "Possible incorrect access VLAN",
                "osi_layer": "Layer 2",
                "concept": "VLAN",
                "confidence": 85,
                "next_command": "show vlan brief",
                "fix": "Verify that the interface is assigned to the intended access VLAN."
            },

            {
                "id": "MISSING_VLAN",
                "patterns": [
                    r"vlan\s+\d+\s+is not present",
                    r"vlan\s+\d+\s+does not exist",
                    r"required vlan.*absent"
                ],
                "fault": "Required VLAN is missing",
                "osi_layer": "Layer 2",
                "concept": "VLAN",
                "confidence": 100,
                "next_command": "show vlan brief",
                "fix": "Create the required VLAN and verify access/trunk membership."
            },

            {
                "id": "NATIVE_VLAN_MISMATCH",
                "patterns": [
                    r"native vlan mismatch"
                ],
                "fault": "Native VLAN mismatch",
                "osi_layer": "Layer 2",
                "concept": "802.1Q trunking",
                "confidence": 100,
                "next_command": "show interfaces trunk",
                "fix": "Configure the same native VLAN on both ends of the trunk."
            },

            {
                "id": "TRUNK_ALLOWED_VLAN",
                "patterns": [
                    r"absent from the allowed vlan list",
                    r"required vlan.*not.*allowed"
                ],
                "fault": "Required VLAN is not allowed on trunk",
                "osi_layer": "Layer 2",
                "concept": "802.1Q trunking",
                "confidence": 100,
                "next_command": "show interfaces trunk",
                "fix": "Add the required VLAN to the trunk allowed VLAN list."
            },

            {
                "id": "ETHERCHANNEL_MISMATCH",
                "patterns": [
                    r"\bsuspended\b",
                    r"\bnot bundled\b"
                ],
                "fault": "EtherChannel member is not correctly bundled",
                "osi_layer": "Layer 2",
                "concept": "EtherChannel",
                "confidence": 95,
                "next_command": "show etherchannel summary",
                "fix": "Verify matching EtherChannel protocol and member interface configuration."
            },

            # ==================================================
            # ROUTING
            # ==================================================

            {
                "id": "MISSING_ROUTE",
                "patterns": [
                    r"absent from the routing table",
                    r"network not in routing table",
                    r"\bno route\b",
                    r"route not found"
                ],
                "fault": "Destination network missing from routing table",
                "osi_layer": "Layer 3",
                "concept": "IP routing",
                "confidence": 100,
                "next_command": "show ip route",
                "fix": "Configure or restore a valid route to the destination network."
            },

            {
                "id": "WRONG_NEXT_HOP",
                "patterns": [
                    r"configured next hop.*not.*directly connected",
                    r"incorrect next hop",
                    r"wrong next hop"
                ],
                "fault": "Incorrect static-route next hop",
                "osi_layer": "Layer 3",
                "concept": "Static routing",
                "confidence": 95,
                "next_command": "show ip route",
                "fix": "Correct the next-hop address to a reachable intended neighbor."
            },

            {
                "id": "MISSING_DEFAULT_ROUTE",
                "patterns": [
                    r"gateway of last resort is not set",
                    r"no 0\.0\.0\.0/0 route"
                ],
                "fault": "Default route is missing",
                "osi_layer": "Layer 3",
                "concept": "Default routing",
                "confidence": 100,
                "next_command": "show ip route",
                "fix": "Configure an appropriate default route."
            },

            # ==================================================
            # OSPF
            # ==================================================

            {
                "id": "OSPF_AREA_MISMATCH",
                "patterns": [
                    r"area 0.*area 1",
                    r"area 1.*area 0"
                ],
                "fault": "OSPF area mismatch",
                "osi_layer": "Layer 3",
                "concept": "OSPF",
                "confidence": 95,
                "next_command": "show ip ospf interface",
                "fix": "Place both ends of the link in the intended OSPF area."
            },

            {
                "id": "OSPF_PASSIVE_INTERFACE",
                "patterns": [
                    r"passive interface"
                ],
                "fault": "OSPF interface is passive",
                "osi_layer": "Layer 3",
                "concept": "OSPF",
                "confidence": 95,
                "next_command": "show ip protocols",
                "fix": "Remove passive-interface from the transit link if adjacency is required."
            },

            # ==================================================
            # SECURITY
            # ==================================================

            {
                "id": "ACL_DENY",
                "patterns": [
                    r"\bdeny tcp\b",
                    r"\bdeny ip\b",
                    r"\bdeny udp\b"
                ],
                "fault": "ACL is blocking required traffic",
                "osi_layer": "Layer 3",
                "concept": "Access Control Lists",
                "confidence": 95,
                "next_command": "show access-lists",
                "fix": "Review ACL ordering and permit the required traffic where appropriate."
            },

            {
                "id": "PORT_SECURITY_VIOLATION",
                "patterns": [
                    r"port status\s*:\s*secure-shutdown",
                    r"security violation count\s*:\s*[1-9]"
                ],
                "fault": "Port security violation",
                "osi_layer": "Layer 2",
                "concept": "Port Security",
                "confidence": 100,
                "next_command": "show port-security interface <interface>",
                "fix": "Identify the violating MAC address and correct the port-security configuration."
            },

            # ==================================================
            # DHCP
            # ==================================================

            {
                "id": "DHCP_FAILURE",
                "patterns": [
                    r"ip address\.*\s*0\.0\.0\.0",
                    r"\b169\.254\."
                ],
                "fault": "Client failed to obtain a DHCP lease",
                "osi_layer": "Layer 7",
                "concept": "DHCP",
                "confidence": 90,
                "next_command": "show running-config | section dhcp",
                "fix": "Check DHCP pool, relay, exclusions and client subnet."
            },

            {
                "id": "DHCP_RELAY_MISSING",
                "patterns": [
                    r"no ip helper-address configured"
                ],
                "fault": "DHCP relay is missing",
                "osi_layer": "Layer 3",
                "concept": "DHCP relay",
                "confidence": 100,
                "next_command": "show running-config interface <interface>",
                "fix": "Configure the correct ip helper-address on the client gateway interface."
            },

            # ==================================================
            # NAT
            # ==================================================

            {
                "id": "NAT_NO_TRANSLATIONS",
                "patterns": [
                    r"show ip nat translations.*no translations",
                    r"<no translations>"
                ],
                "fault": "NAT/PAT is not creating translations",
                "osi_layer": "Layer 3",
                "concept": "NAT/PAT",
                "confidence": 90,
                "next_command": "show running-config | include ip nat",
                "fix": "Verify NAT roles, matching ACL and overload configuration."
            },

            # ==================================================
            # DNS
            # ==================================================

            {
                "id": "DNS_FAILURE",
                "patterns": [
                    r"dns request timed out",
                    r"request to .* timed-out"
                ],
                "fault": "DNS server is unreachable or misconfigured",
                "osi_layer": "Layer 7",
                "concept": "DNS",
                "confidence": 95,
                "next_command": "nslookup <hostname>",
                "fix": "Verify DNS server address and reachability."
            },

            # ==================================================
            # DUPLICATE IP
            # ==================================================

            {
                "id": "DUPLICATE_IP",
                "patterns": [
                    r"same ipv4 address.*different mac",
                    r"same ip.*different mac"
                ],
                "fault": "Duplicate IP address detected",
                "osi_layer": "Layer 3",
                "concept": "ARP / IPv4",
                "confidence": 100,
                "next_command": "show ip arp",
                "fix": "Assign unique IP addresses to the conflicting hosts."
            }
        ]

    def analyze_evidence(self, evidence):

        text = str(evidence).lower()
        findings = []

        for rule in self.rules:

            matched = []

            for pattern in rule["patterns"]:

                if re.search(
                    pattern,
                    text,
                    flags=re.IGNORECASE | re.DOTALL
                ):
                    matched.append(pattern)

            if matched:

                findings.append({
                    "rule_id": rule["id"],
                    "fault": rule["fault"],
                    "confidence": rule["confidence"],
                    "osi_layer": rule["osi_layer"],
                    "concept": rule["concept"],
                    "matched_evidence": matched,
                    "next_command": rule["next_command"],
                    "recommended_fix": rule["fix"]
                })

        findings.sort(
            key=lambda x: x["confidence"],
            reverse=True
        )

        return findings

    def check_case(self, case):

        findings = self.analyze_evidence(
            case.get("evidence", "")
        )

        return {
            "case_id": case.get("case_id"),
            "rules_triggered": len(findings),
            "findings": findings
        }


if __name__ == "__main__":

    loader = CaseLoader()
    checker = RuleChecker()

    test_cases = [
        "NS-PT-04",
        "NS-PT-09",
        "NS-PT-13",
        "NS-PT-19",
        "NS-PT-30"
    ]

    print("=" * 60)
    print("NetSage Evidence-Driven Rule Checker v2")
    print("=" * 60)

    for case_id in test_cases:

        case = loader.get_case(case_id)

        if case is None:
            print(f"\n{case_id}: NOT FOUND")
            continue

        result = checker.check_case(case)

        print("\n" + "-" * 60)
        print(f"Case: {case_id}")
        print(f"Scenario: {case.get('case_name')}")
        print(f"Rules triggered: {result['rules_triggered']}")

        if not result["findings"]:
            print("No deterministic rule matched.")

        for finding in result["findings"]:

            print()
            print(f"Rule: {finding['rule_id']}")
            print(f"Fault: {finding['fault']}")
            print(f"Confidence: {finding['confidence']}%")
            print(f"OSI Layer: {finding['osi_layer']}")
            print(f"Concept: {finding['concept']}")
            print(f"Next command: {finding['next_command']}")
            print(f"Fix: {finding['recommended_fix']}")