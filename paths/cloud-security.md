# Cloud security

*Last reviewed: November 2026*

> Secure the platforms and workloads organisations run on AWS, Azure, Google Cloud and Kubernetes.

Most new systems run in the cloud, and most cloud breaches come from misconfiguration and over-broad permissions rather than clever exploits. Cloud security engineers design secure account structures, write guardrails as code, review architectures, and find and fix risky configurations before attackers do.

## What the work involves

- Designing identity and permission models in one or more clouds
- Writing guardrails and policies as code, and building secure templates teams can reuse
- Running cloud security posture management and fixing what it finds
- Reviewing architectures for new services
- Securing containers and Kubernetes
- Detection and response for cloud environments

## Roles along the way

| Level | Typical titles | What changes |
|---|---|---|
| Entry | Cloud security analyst, junior cloud security engineer | Triage posture findings; fix misconfigurations |
| Mid | Cloud security engineer, platform security engineer | Build guardrails; design account structure; review architectures |
| Senior | Senior/principal cloud security engineer, cloud security architect | Set cloud security strategy across the organisation |

**Framework names:** NICE *Cybersecurity Architecture*, *Systems Security Analysis*; ECSF *Cybersecurity Architect*, *Cybersecurity Implementer*.

## Skills that matter

- Deep knowledge of one cloud provider, working knowledge of another
- Identity and access management in the cloud: roles, policies, federation
- Infrastructure as code such as Terraform
- Containers and Kubernetes
- Networking in cloud environments
- Scripting and automation

## How people get in

The most common route is from cloud, DevOps or platform engineering: you already know how the systems are built. Security operations analysts who specialise in cloud logs are another source.

## Trade-offs

- **Constant platform churn:** AWS, Azure, Google Cloud and Kubernetes add services and change defaults continuously, so knowledge ages quickly.
- **High blast radius:** a tight IAM policy or network guardrail can break production workloads if rolled out without careful testing.
- **Multi-cloud sprawl:** many organisations run more than one cloud plus SaaS platforms, stretching small teams across very different permission models.

## Learn for free

- [AWS Skill Builder](https://skillbuilder.aws/), [Microsoft Learn](https://learn.microsoft.com/en-us/training/) and [Google Cloud Skills Boost](https://www.cloudskillsboost.google/)
- [AWS Well-Architected Security Pillar](https://docs.aws.amazon.com/wellarchitected/latest/framework/security.html): cloud security design principles that carry across providers
- [CSA Security Guidance](https://cloudsecurityalliance.org/research/guidance): the body of knowledge behind the CCSK
- [Kubernetes security documentation](https://kubernetes.io/docs/concepts/security/)
- [Hacking the Cloud](https://hackingthe.cloud/): an encyclopaedia of cloud attack techniques

## Practise

- [Pwned Labs](https://pwnedlabs.io/) (free tier) and [The Ultimate Cloud Security Championship](https://www.cloudsecuritychampionship.com/) for hosted browser-based AWS, Azure, Google Cloud and Kubernetes scenarios that do not require your own cloud account
- [flaws.cloud](http://flaws.cloud/) / [flaws2.cloud](http://flaws2.cloud/) and [CloudGoat](https://github.com/RhinoSecurityLabs/cloudgoat) for AWS misconfiguration and attack/defence labs (set a budget alert before deploying into your own account)
- [BadZure](https://github.com/mvelazc0/BadZure) to deploy intentionally misconfigured Microsoft Entra ID tenants and Azure subscriptions with end-to-end identity and infrastructure escalation paths, or the [Microsoft Sentinel Training Lab](https://github.com/Azure/Azure-Sentinel/tree/master/Tools/Microsoft-Sentinel-Training-Lab) for hands-on Azure detection and investigation
- [AzureGoat](https://github.com/ine-labs/AzureGoat) and [GCPGoat](https://github.com/ine-labs/GCPGoat) to deploy vulnerable Azure and Google Cloud environments via Terraform, practise finding and fixing IAM and serverless misconfigurations, and tear them down afterwards
- [Kubernetes Goat](https://github.com/madhuakula/kubernetes-goat) locally to practise finding and fixing common container and cluster misconfigurations
- [Stratus Red Team](https://github.com/DataDog/stratus-red-team) to detonate individual cloud attack techniques across AWS, Azure, Google Cloud, Entra ID or Kubernetes in a disposable test account, then verify whether your audit logs catch them
- Build a multi-account AWS, Azure or Google Cloud landing zone in Terraform with identity boundaries, centralised logging and policy-as-code guardrails, and publish it

## Ready to apply

You are ready to interview for a cloud security role when you can:

- Trace how IAM policy evaluation works in at least one major cloud (including organisation guardrails, role assumption and least-privilege boundaries)
- Write reusable infrastructure-as-code templates (such as Terraform) with secure networking, encryption and logging defaults
- Explain common cloud attack paths—credential theft, privilege escalation, public storage exposure and container escape—and how to detect them in audit logs
- Prioritise posture-management alerts by actual reachability and blast radius rather than raw severity counts

Practise security engineering and build interview scenarios and review common rejection traps in [Interview preparation](../guides/interview-preparation.md#build).

## Certifications

Starting: a cloud provider's foundational certification. Building: CCSK, AWS Certified Security – Specialty, Microsoft AZ-500, Google Professional Cloud Security Engineer. Advanced: CCSP, GIAC GCLD or GPCS. See [Certifications](../guides/certifications.md).

## Neighbouring paths

[Security engineering](security-engineering-architecture.md) · [Identity and access management](identity-access-management.md) · [Application security](application-security.md) · [Security operations](security-operations.md) · [Detection engineering](detection-engineering.md) · [Vulnerability management](vulnerability-management.md) · [AI security engineering](ai-security-engineering.md)

---

[← All paths](../README.md#the-paths) · [Guides](../README.md#start-here)
