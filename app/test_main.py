from main import recommend_priority, recommend_category


def test_critical_production_incident():
    assert recommend_priority(
        "Production system is down",
        "Critical outage affecting users"
    ) == "P1"


def test_vpn_ticket():
    assert recommend_priority(
        "VPN issue",
        "Unable to connect to company VPN"
    ) == "P2"


def test_performance_ticket():
    assert recommend_priority(
        "Laptop performance",
        "Laptop is running slowly and overheating"
    ) == "P3"


def test_default_priority():
    assert recommend_priority(
        "New software request",
        "Need help with a general question"
    ) == "P4"


def test_security_category():
    assert recommend_category(
        "Suspicious phishing email",
        "Received an unexpected email"
    ) == "Security"


def test_network_category():
    assert recommend_category(
        "VPN issue",
        "Cannot connect to VPN"
    ) == "Network"


def test_hardware_category():
    assert recommend_category(
        "Laptop overheating",
        "Laptop gets very hot"
    ) == "Hardware"


def test_access_category():
    assert recommend_category(
        "GitLab access denied",
        "Getting 403 error"
    ) == "Access"
