# SONiC Predictive Failure Analyzer & Troubleshooting Engine

A rule-based diagnostics system for the SONiC Network Operating System.
It parses multiple SONiC logs, detects failures using deterministic rule sets, assigns severity levels, and generates clean troubleshooting reports in both text and HTML formats.

---

## Architecture Diagram

```
                     +-------------------------------+
                     |            main.py            |
                     |     Pipeline Orchestration    |
                     +---------------+---------------+
                                     |
                                     v
                    +----------------+----------------+
                    |           Log Reader            |
                    |       parser/log_reader.py      |
                    +----------------+----------------+
                                     |
                                     v
         +---------------------------+------------------------------+
         |                        Rule Engine                       |
         |                           rules/                         |
         +------------+-------------------+--------------------------+
                      |                   |
                      |                   |
        +-------------+--+       +--------+-------------------------------+
        |   BGP Rules     |       |    Interface Rules                    |
        | bgp_rules.py    |       | interface_rules.py                    |
        +-----------------+       +----------------------------------------+
                      |                   |
                      |                   |
        +-------------+--+       +--------+-------------------------------+
        |   LLDP Rules    |       |    Teamd/LAG Rules                    |
        | lldp_rules.py   |       | teamd_rules.py                        |
        +-----------------+       +----------------------------------------+
                                     |
                                     v
                         +-----------+-----------+
                         |     Issue Aggregator   |
                         +-----------+-----------+
                                     |
                                     v
                         +-----------+-----------+
                         |       Report Writer    |
                         | reports/report_writer.py
                         |   HTML / Text Output   |
                         +------------------------+
```

---

## Features

* **Deterministic Rule-Based Engine**
  Uses Python regex and conditional logic to detect SONiC issues.
  No external libraries or dependencies.

* **Multi-Log Support**
  Processes:

  * `syslog`
  * `bgpd.log`
  * `lldp.log`
  * `teamd.log`

* **Failure Detection**

  * BGP neighbor down/flap/reset
  * Interface down, flapping, admin-down
  * LLDP neighbor timeouts
  * LAG/Teamd member failures

* **Severity Classification**
  Each issue is mapped to: CRITICAL, HIGH, MEDIUM, or LOW.

* **Automated Reports**
  Generates:

  * `report_TIMESTAMP.html`
  * `report_TIMESTAMP.txt`

---

## Project Structure

```
SONIC-PREDICTIVE-FAILURE-ANALYZER/
├── main.py
├── parser/
│   ├── __init__.py
│   └── log_reader.py
├── rules/
│   ├── __init__.py
│   ├── bgp_rules.py
│   ├── interface_rules.py
│   ├── lldp_rules.py
│   └── teamd_rules.py
├── reports/
│   ├── __init__.py
│   └── report_writer.py
└── logs/
```

---

## Example Console Output

```
[1/4] Reading log files...
  - syslog: 1420 lines
  - bgpd.log: 812 lines
  - lldp.log: 233 lines
  - teamd.log: 401 lines

[2/4] Applying rule sets...
  - BGP issues: 3
  - Interface issues: 4
  - LLDP issues: 2
  - LAG issues: 1

[3/4] Total issues detected: 10

[4/4] Reports generated:
  - reports/report_20251123_210133.html
  - reports/report_20251123_210133.txt
```

---

## Sample Report Snippet (Text)

```
Issue Type: BGP_NEIGHBOR_DOWN
Timestamp: 2025-11-23 10:22:13
Severity: CRITICAL
Details:
  - Neighbor 10.1.1.2 is down.
Troubleshooting:
  1. Verify physical link status.
  2. Confirm BGP configuration on both ends.
  3. Run "show ip bgp summary".

--------------------------------------------------------

Issue Type: INTERFACE_DOWN
Timestamp: 2025-11-23 10:22:15
Severity: HIGH
Details:
  - Ethernet12 link down detected.
Troubleshooting:
  1. Check cable or transceiver.
  2. Inspect interface counters.
  3. Run "show interface Ethernet12".
```

---

## Rule Sets

### BGP

* Neighbor down
* Session reset
* Flap frequency
* Hold timer expiration
* Prefix limit exceeded

### Interface

* Link down
* Link flap detection
* Admin-down
* CRC/FCS error checks
* Speed/duplex mismatch

### LLDP

* Missing neighbor
* LLDP timeout
* TLV errors

### Teamd / LAG

* Member down
* LACP timeout
* Mismatched LAG configuration
* PortChannel failures

---

## How to Add Custom Rules

1. Open the appropriate file inside `rules/`
2. Add a new regex or string pattern
3. Return a dictionary containing:

   * issue_type
   * timestamp
   * severity
   * interface/neighbor
   * troubleshooting list

No other modifications required.

---

## 👤 About Me

I'm Vamsi Reddy Galiveeti, a software engineer who enjoys building systems that behave like real networking platforms.  
My interests revolve around C++, Python, system design, cloud networking, SONiC, FRR, and data-center routing.  
I love writing clean, understandable code and recreating real-world scenarios in small, focused tools.

📧 **Email:** vamsigaliveetivr@gmail.com  
📍 **Location:** Dallas, TX  
🔗 **LinkedIn:** https://www.linkedin.com/in/vamsireddygaliveeti  


---
