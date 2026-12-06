# Hardware, IoT and embedded security

*Last reviewed: November 2026*

> Secure connected devices, firmware, chips and wireless interfaces—from consumer IoT to vehicles and medical devices.

Software security assumes an operating system, regular patching and a trustworthy CPU underneath. Hardware and embedded security starts where those assumptions break: tiny microcontrollers running C with no memory protection, debug headers left exposed on circuit boards, firmware images shipped for ten years without updates, and radios that speak over Bluetooth or sub-GHz bands. Practitioners in this path both assess devices and help product teams design secure boot chains, hardware roots of trust and safe update mechanisms.

## What the work involves

- Extracting, unpacking and analysing device firmware (Linux-based images and bare-metal RTOS binaries)
- Auditing physical debug and bus interfaces such as UART, JTAG, SWD, SPI and I2C
- Inspecting wireless and radio protocols including BLE, Wi-Fi, Zigbee, LoRa and cellular modems
- Designing and reviewing hardware security architectures: secure boot, cryptographic key storage, trusted execution environments and signed over-the-air updates
- Threat modelling connected products against sector standards such as ISO/SAE 21434 and UNECE R155 (automotive) or medical device security guidance
- Finding and fixing low-level memory, authentication and supply-chain flaws before devices reach manufacturing

## Roles along the way

| Level | Typical titles | What changes |
|---|---|---|
| Entry | Junior embedded security engineer, IoT security analyst | Extract firmware, run automated static checks, triage known component flaws |
| Mid | Embedded security engineer, hardware security consultant, automotive/medical product security engineer | Reverse engineer custom binaries, probe boards and radios, lead device threat models |
| Senior | Principal hardware security architect, staff embedded security researcher | Define silicon-to-cloud security architecture, fault-injection and side-channel testing, set product standards |

**Framework names:** NICE *Secure Systems Development*, *Systems Testing and Evaluation*, *Technology Research and Development*; ECSF *Cybersecurity Implementer*, *Cybersecurity Researcher*, *Penetration Tester*.

## Skills that matter

- C, C++, Python and comfort reading ARM, MIPS or RISC-V assembly
- Embedded Linux internals, bootloaders (such as U-Boot) and real-time operating systems
- Reverse engineering with tools such as Ghidra and firmware unpackers
- Basic electronics: reading schematics, using a multimeter, logic analyser and USB-to-serial adapter safely
- Applied cryptography for devices: code signing, certificate provisioning, hardware security modules and secure elements
- Wireless protocol fundamentals (Bluetooth Low Energy, Wi-Fi, short-range RF) and serial buses

## How people get in

The shortest route is from embedded software engineering, electrical engineering or firmware development: you already understand toolchains, datasheets and hardware constraints. Offensive security consultants and vulnerability researchers who enjoy low-level systems also cross over by starting with router firmware analysis and moving down to physical boards.

## Trade-offs

- **Bench equipment and on-site work:** while firmware analysis starts on a laptop, deeper hardware work needs physical devices, logic analysers, programmers and probes, and regulated automotive or medical labs often require on-site attendance.
- **Smaller specialist job market:** there are far fewer openings than in cloud security, AppSec or SOC, and hiring clusters around hardware hubs (semiconductors, automotive, medical devices, defence and specialist consultancies).
- **Slow hardware lifecycles:** unlike a web app you can patch in an hour, a flaw in silicon or a sealed field device can be impossible to fix once shipped, so design reviews happen years before a product launches.

## Learn for free

- [OpenSecurityTraining2](https://ost2.fyi/): free, deep courses on computer architecture, ARM/x86 assembly, firmware internals and reverse engineering
- [OWASP IoT Security Testing Guide (ISTG)](https://github.com/OWASP/owasp-istg) and [OWASP Firmware Security Testing Methodology](https://github.com/scriptingxss/owasp-fstm): structured open methodologies for testing connected devices and firmware
- [MITRE EMB3D](https://emb3d.mitre.org/): a public threat model mapping embedded device properties to hardware, firmware and network threats and mitigations
- [Ghidra](https://ghidra-sre.org/): free, open-source reverse-engineering suite with strong ARM, MIPS and RISC-V support
- [Binwalk](https://github.com/ReFirmLabs/binwalk) and [EMBA](https://github.com/e-m-b-a/emba): open-source tools for extracting and analysing embedded firmware images

## Practise

- Download [OWASP IoTGoat](https://github.com/OWASP/IoTGoat) (a deliberately insecure OpenWrt router firmware), extract its filesystem with [Binwalk](https://github.com/ReFirmLabs/binwalk) and run an automated analysis with [EMBA](https://github.com/e-m-b-a/emba)—no physical hardware required
- Emulate OWASP IoTGoat in QEMU, locate hardcoded credentials, weak services and command-injection bugs, and write a clear remediation report
- Extract an embedded Linux binary from a public router firmware image, load it into [Ghidra](https://ghidra-sre.org/), annotate its authentication or parsing logic and publish your methodology
- Threat model a connected medical pump or automotive electronic control unit using [MITRE EMB3D](https://emb3d.mitre.org/), specifying how secure boot, debug-port locking and signed updates would mitigate the top risks
- Once comfortable in software, buy a cheap second-hand home router or microcontroller development board, identify its UART pins with a multimeter and capture its boot console safely

## Ready to apply

You are ready to interview for a hardware, IoT or embedded security role when you can:

- Unpack an embedded Linux firmware image, locate configuration files, private keys and custom binaries, and emulate or analyse a target service
- Explain how a secure boot chain works from immutable ROM through bootloader to signed OS image, and where common implementations break
- Describe how physical debug interfaces (UART, JTAG, SWD) and external flash chips are abused in the field and how to lock them down in production
- Threat model a connected device end to end—hardware, firmware, local radio, mobile companion app and cloud backend—and propose pragmatic engineering fixes

Practise security engineering and build interview scenarios and review common rejection traps in [Interview preparation](../guides/interview-preparation.md#build).

## Certifications

Starting: Security+. Building and advanced: there is no widely used certification ladder for this path; published firmware analyses, hardware write-ups and open-source tooling carry far more weight. See [Certifications](../guides/certifications.md).

## Neighbouring paths

[Vulnerability research](vulnerability-research.md) · [OT and industrial security](ot-industrial-security.md) · [Application and product security](application-security.md) · [Security engineering and architecture](security-engineering-architecture.md)

---

[← All paths](../README.md#the-paths) · [Guides](../README.md#start-here)
