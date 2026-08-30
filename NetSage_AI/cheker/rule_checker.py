def check_duplicate_ip(ip_addresses):
    """
    Check whether duplicate IP addresses exist.
    """

    duplicates = []

    for ip in ip_addresses:
        if ip_addresses.count(ip) > 1 and ip not in duplicates:
            duplicates.append(ip)

    if not duplicates:
        return {
            "status": "PASS",
            "message": "No duplicate IP addresses detected."
        }

    return {
        "status": "FAIL",
        "message": f"Duplicate IP address(es) detected: {duplicates}"
    }


def check_subnet_mask(expected_mask, observed_mask):
    """
    Compare expected subnet mask with observed subnet mask.
    """

    if expected_mask == observed_mask:
        return {
            "status": "PASS",
            "message": "Subnet mask configuration is correct."
        }

    return {
        "status": "FAIL",
        "message": f"Subnet mask mismatch detected. Expected "
                   f"{expected_mask}, but observed {observed_mask}."
    }


def check_gateway(expected_gateway, observed_gateway):
    """
    Compare expected gateway with observed gateway.
    """

    if expected_gateway == observed_gateway:
        return {
            "status": "PASS",
            "message": "Default gateway configuration is correct."
        }

    return {
        "status": "FAIL",
        "message": f"Gateway mismatch detected. Expected "
                   f"{expected_gateway}, but observed {observed_gateway}."
    }


def check_vlan_trunk(expected_vlan, observed_vlan):
    """
    Compare expected VLAN with observed VLAN.
    """

    if expected_vlan == observed_vlan:
        return {
            "status": "PASS",
            "message": "VLAN configuration is correct."
        }

    return {
        "status": "FAIL",
        "message": f"VLAN mismatch detected. Expected VLAN "
                   f"{expected_vlan}, but observed VLAN {observed_vlan}."
    }


def check_interface_status(expected_status, observed_status):
    """
    Compare expected interface status with observed status.
    """

    if expected_status.lower() == observed_status.lower():
        return {
            "status": "PASS",
            "message": "Interface status is correct."
        }

    return {
        "status": "FAIL",
        "message": f"Interface status mismatch. Expected "
                   f"{expected_status}, but observed {observed_status}."
    }


def check_ip_address(expected_ip, observed_ip):
    """
    Compare expected IP address with observed IP address.
    """

    if expected_ip == observed_ip:
        return {
            "status": "PASS",
            "message": "IP address configuration is correct."
        }

    return {
        "status": "FAIL",
        "message": f"IP address mismatch. Expected {expected_ip}, "
                   f"but observed {observed_ip}."
    }


def check_missing_route(expected_route, observed_routes):
    """
    Check whether the required route exists.
    """

    if expected_route in observed_routes:
        return {
            "status": "PASS",
            "message": f"Required route {expected_route} is present."
        }

    return {
        "status": "FAIL",
        "message": f"Required route {expected_route} is missing."
    }


def diagnose_case(expected, observed):
    """
    Run all available deterministic checks.
    """

    results = {}

    # VLAN check
    if "vlan" in expected and "vlan" in observed:
        results["vlan_check"] = check_vlan_trunk(
            expected["vlan"],
            observed["vlan"]
        )

    # Interface status check
    if "interface_status" in expected and "interface_status" in observed:
        results["interface_check"] = check_interface_status(
            expected["interface_status"],
            observed["interface_status"]
        )

    # IP address check
    if "ip_address" in expected and "ip_address" in observed:
        results["ip_check"] = check_ip_address(
            expected["ip_address"],
            observed["ip_address"]
        )

    # Subnet mask check
    if "subnet_mask" in expected and "subnet_mask" in observed:
        results["subnet_mask_check"] = check_subnet_mask(
            expected["subnet_mask"],
            observed["subnet_mask"]
        )

    # Gateway check
    if "gateway" in expected and "gateway" in observed:
        results["gateway_check"] = check_gateway(
            expected["gateway"],
            observed["gateway"]
        )

    # Duplicate IP check
    if "ip_addresses" in observed:
        results["duplicate_ip_check"] = check_duplicate_ip(
            observed["ip_addresses"]
        )

    # Missing route check
    if "required_route" in expected and "routes" in observed:
        results["route_check"] = check_missing_route(
            expected["required_route"],
            observed["routes"]
        )

    return results


if __name__ == "__main__":

    expected_state = {
        "vlan": 20,
        "interface_status": "up",
        "ip_address": "192.168.20.1",
        "subnet_mask": "255.255.255.0",
        "gateway": "192.168.20.1",
        "required_route": "192.168.30.0/24"
    }

    observed_state = {
        "vlan": 30,
        "interface_status": "up",
        "ip_address": "192.168.20.1",
        "subnet_mask": "255.255.0.0",
        "gateway": "192.168.20.254",
        "ip_addresses": [
            "192.168.20.10",
            "192.168.20.11",
            "192.168.20.10"
        ],
        "routes": [
            "192.168.40.0/24"
        ]
    }

    results = diagnose_case(
        expected_state,
        observed_state
    )

    print("\n==========================================")
    print("       NetSage Rule Checker")
    print("==========================================\n")

    for check, result in results.items():

        print(
            f"{check}: {result['status']}"
        )

        print(
            result["message"]
        )

        print()