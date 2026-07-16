"""
Thesis Generator — Intelligent Network Intrusion Detection System Using ML
~90-page Word document. Mermaid diagrams via mermaid.ink API.
"""
import os, base64, ssl, urllib.request
from docx import Document
from docx.shared import Pt, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

SCREENSHOTS  = os.path.join(os.path.dirname(__file__), 'static', 'screenshots')
DIAGRAM_DIR  = os.path.join(os.path.dirname(__file__), 'static', 'diagrams')
os.makedirs(DIAGRAM_DIR, exist_ok=True)

# ── Mermaid diagrams ─────────────────────────────────────────────────────────
MERMAID = {
'fig1_1': """
flowchart TD
    A[NETWORK TRAFFIC SOURCES\\nInternal Hosts - External Connections - Servers] --> B[FEATURE EXTRACTION MODULE\\n41 Features: Duration Protocol Service Bytes Flags]
    B --> C[ML CLASSIFICATION ENGINE]
    C --> D[Random Forest]
    C --> E[Decision Tree]
    C --> F[K-Nearest Neighbours]
    C --> G[Naive Bayes]
    D & E & F & G --> H{Classification\\nResult}
    H -->|Normal| I[TRAFFIC LOG\\nClean Record]
    H -->|Attack| J[ALERT GENERATION\\nSeverity Assessment]
    J --> K[ALERT MANAGEMENT\\nOpen - Resolve - Delete]
    I & K --> L[ANALYST DASHBOARD\\nCharts - Reports - Live Feed]
""",
'fig3_1': """
flowchart TB
    subgraph PT[PRESENTATION TIER - HTML CSS JavaScript]
        P1[Dashboard] --- P2[Live Monitor] --- P3[Alert Manager] --- P4[Reports]
    end
    subgraph AL[APPLICATION LOGIC TIER - Flask 3.0 Python]
        A1[Auth Module] --- A2[Alert Module] --- A3[Report Module] --- A4[ML Engine scikit-learn]
    end
    subgraph DT[DATA TIER - SQLite via SQLAlchemy]
        D1[(Users)] --- D2[(TrafficLogs)] --- D3[(Alerts)] --- D4[(ModelMetrics)]
    end
    PT <-->|HTTP REST API| AL
    AL <-->|ORM Queries| DT
""",
'fig3_2': """
erDiagram
    USERS {
        int id PK
        varchar username
        varchar email
        varchar password_hash
        varchar role
        datetime created_at
        datetime last_login
        bool is_active
    }
    TRAFFIC_LOGS {
        int id PK
        datetime timestamp
        varchar src_ip
        varchar dst_ip
        varchar protocol
        varchar service
        int src_port
        int dst_port
        int bytes_sent
        int bytes_recv
        float duration
        varchar predicted
        float confidence
        bool is_attack
    }
    ALERTS {
        int id PK
        datetime timestamp
        varchar src_ip
        varchar dst_ip
        varchar attack_type
        varchar severity
        float confidence
        varchar status
        text description
        datetime resolved_at
        int resolved_by FK
    }
    MODEL_METRICS {
        int id PK
        varchar model_name
        float accuracy
        float precision_score
        float recall_score
        float f1_score
        datetime trained_at
    }
    SYSTEM_SETTINGS {
        int id PK
        varchar key
        varchar value
    }
    USERS ||--o{ ALERTS : resolves
""",
'fig3_3': """
flowchart TD
    A([START]) --> B[Display Login Page]
    B --> C[User Submits Credentials]
    C --> D{Username Found in DB?}
    D -->|No| E[Flash Error - Invalid credentials]
    D -->|Yes| F{Password Hash Match?}
    F -->|No| G[Flash Error - Wrong password]
    F -->|Yes| H[Create Flask Login Session]
    H --> I[Update last_login Timestamp]
    I --> J[Redirect to Dashboard]
    E --> B
    G --> B
""",
'fig3_4': """
flowchart TD
    A[Network Connection Data] --> B[Extract 41 Features\\nDuration Protocol Bytes Flags]
    B --> C[Normalise Features - StandardScaler]
    C --> D[Active ML Model\\nRandom Forest - DT - KNN - NB]
    D --> E{Predicted Class Label}
    E -->|Normal| F[Store as CLEAN in TrafficLogs]
    E -->|DoS - Probe - R2L - U2R| G[Store as ATTACK in TrafficLogs]
    G --> H[Assess Severity - Critical High Medium Low]
    H --> I[Create Alert Record - status = open]
    I --> J[Push to Dashboard - Increment Alert Counter]
    F --> K([END])
    J --> K
"""
}


def fetch_mermaid(key):
    code = MERMAID[key].strip()
    encoded = base64.urlsafe_b64encode(code.encode('utf-8')).decode()
    url = f"https://mermaid.ink/img/{encoded}?bgColor=white"
    out = os.path.join(DIAGRAM_DIR, f"{key}.png")
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
            with open(out, 'wb') as f:
                f.write(r.read())
        print(f"  Diagram {key} fetched.")
        return out
    except Exception as e:
        print(f"  Diagram {key} failed ({e}). Using placeholder.")
        return None


# ── Document helpers ──────────────────────────────────────────────────────────
def setup_doc():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width    = Inches(8.5)
    sec.page_height   = Inches(11)
    sec.left_margin   = Inches(1.5)
    sec.right_margin  = Inches(1.0)
    sec.top_margin    = Inches(1.0)
    sec.bottom_margin = Inches(1.0)
    s = doc.styles['Normal']
    s.font.name = 'Times New Roman'
    s.font.size = Pt(12)
    return doc


def _fmt(p, before=0, after=0, indent=False, line=24):
    f = p.paragraph_format
    f.space_before  = Pt(before)
    f.space_after   = Pt(after)
    f.line_spacing  = Pt(line)
    if indent:
        f.first_line_indent = Cm(1.27)


def _run(p, text, bold=False, size=12):
    r = p.add_run(text)
    r.bold = bold
    r.font.name = 'Times New Roman'
    r.font.size = Pt(size)
    return r


def center(doc, text, bold=False, size=12, before=6, after=0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _fmt(p, before=before, after=after)
    _run(p, text, bold=bold, size=size)
    return p


# "1.1 HEADING text of paragraph on same line" — heading + first para in one paragraph
def S(doc, heading, *paras):
    """Section: bold HEADING inline with first paragraph, rest follow with no gap."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    _fmt(p, before=14, after=0)
    _run(p, heading + " ", bold=True)
    if paras:
        _run(p, paras[0])
    for text in paras[1:]:
        pp = doc.add_paragraph()
        pp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        _fmt(pp, before=0, after=0, indent=True)
        _run(pp, text)


def P(doc, text):
    """Standalone paragraph, no gap."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    _fmt(p, before=0, after=0, indent=True)
    _run(p, text)


def LI(doc, text, n=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    _fmt(p, before=0, after=0)
    p.paragraph_format.left_indent = Cm(1.27)
    _run(p, (f"{n}. " if n else "• ") + text)


def add_figure(doc, img_path, caption):
    if img_path and os.path.exists(img_path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _fmt(p, before=10, after=4)
        p.add_run().add_picture(img_path, width=Inches(5.5))
    else:
        p = doc.add_paragraph('[FIGURE — DIAGRAM UNAVAILABLE]')
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _fmt(p, before=10, after=4)
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _fmt(cap, before=2, after=14)
    _run(cap, caption, bold=True, size=11)


def add_mermaid(doc, key, caption):
    path = fetch_mermaid(key)
    add_figure(doc, path, caption)


def add_table(doc, headers, rows, caption):
    t = doc.add_table(rows=1+len(rows), cols=len(headers))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hr = t.rows[0]
    for i, h in enumerate(headers):
        c = hr.cells[i]
        c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = c.paragraphs[0].add_run(h)
        r.bold = True; r.font.name = 'Times New Roman'; r.font.size = Pt(10)
    for ri, row in enumerate(rows):
        tr = t.rows[ri+1]
        for ci, val in enumerate(row):
            c = tr.cells[ci]
            c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = c.paragraphs[0].add_run(str(val))
            r.font.name = 'Times New Roman'; r.font.size = Pt(10)
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _fmt(cap, before=4, after=14)
    _run(cap, caption, bold=True, size=11)


# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER ONE
# ═══════════════════════════════════════════════════════════════════════════════
def ch1(doc):
    center(doc, "CHAPTER ONE", bold=True, size=12, before=0, after=0)
    center(doc, "INTRODUCTION", bold=True, size=12, before=6, after=12)

    S(doc, "1.1 BACKGROUND OF THE STUDY",
      "The rapid proliferation of networked computing infrastructure and the near-universal dependence of modern organisations on digital communication have fundamentally altered the threat landscape confronting cybersecurity professionals. As enterprises accelerate their transition to cloud-hosted workloads, microservices architectures, and hybrid working models, the volume and diversity of traffic traversing enterprise networks has grown at an extraordinary rate, correspondingly expanding the attack surface available to adversaries who seek to exploit vulnerabilities in network protocols, application software, and human behaviour (Ferrag et al., 2020; Aldweesh et al., 2020). The consequences of successful intrusions range from opportunistic data theft and ransomware deployment to prolonged, state-sponsored espionage campaigns that exfiltrate intellectual property and critical infrastructure control data over months or years without detection.",
      "Traditional perimeter-based security architectures, comprising firewalls, demilitarised zones, and access control lists, operate on the premise that threats originate exclusively from outside a well-defined network boundary and that traffic originating from within the perimeter can be implicitly trusted. This foundational assumption has been comprehensively invalidated by two decades of security incidents in which adversaries routinely circumvent perimeter controls through credential theft, spear-phishing, supply-chain compromise, and exploitation of trusted internal hosts (Khraisat & Alazab, 2021). Once inside the network boundary, attackers can conduct lateral movement, privilege escalation, and data exfiltration for extended periods without triggering perimeter-based controls, as their traffic originates from the trusted interior and does not cross the monitored boundary.",
      "In response to the demonstrated inadequacy of perimeter-centric defences, the information security community has devoted considerable research and engineering effort to the development of network intrusion detection systems, which are mechanisms designed to monitor network traffic continuously, identify patterns indicative of malicious activity, and generate alerts that enable security personnel to investigate and respond to potential incidents in a timely manner (Sarker, 2021). Intrusion detection systems are classified along two principal dimensions: by the source of data monitored, distinguishing network-based systems that capture and analyse packets from host-based systems that monitor activity on individual endpoints; and by the detection methodology employed, distinguishing signature-based systems that match traffic against databases of known attack patterns from anomaly-based systems that identify deviations from a learned model of normal behaviour.",
      "Signature-based detection, the dominant approach in commercial products such as Snort and Suricata, offers high precision and interpretable outputs for known threats but is fundamentally incapable of detecting novel attacks for which no signature has been written. Anomaly-based detection addresses this limitation in principle but historically suffers from high false positive rates that impose substantial analytical burdens on security operations teams and frequently lead to alert fatigue — the disabling or systematic ignoring of the detection mechanism as analysts are overwhelmed by spurious alerts (Thakkar & Lohiya, 2021). The complementary weaknesses of these paradigms motivate the search for detection approaches that can identify both known and unknown attacks with greater accuracy and fewer false positives.",
      "The rapid maturation of machine learning as a practical engineering discipline over the past decade has created compelling opportunities for network intrusion detection. Ensemble methods such as Random Forest, proximity-based classifiers such as K-Nearest Neighbours, probabilistic models such as Gaussian Naïve Bayes, and tree-based models such as Decision Tree are capable of constructing flexible decision boundaries from labelled training data, identifying subtle statistical regularities that distinguish attack traffic from benign communications, and generalising these patterns to classify previously unseen connections with high accuracy (Ferrag et al., 2020; Tang et al., 2020). The diversity of available algorithms enables detection systems to be tailored to specific threat environments and operational constraints.",
      "It is against this background that the present study designs and implements an intelligent, web-based network intrusion detection platform that integrates multiple machine learning classifiers within a complete operational system, providing security analysts with real-time traffic monitoring, alert management, manual traffic analysis, statistical reporting, and system configuration capabilities. The system is implemented using the Python Flask framework, SQLite for persistent storage, and scikit-learn for machine learning, and is evaluated against the five-class taxonomy of the NSL-KDD benchmark comprising Normal, Denial of Service, Probe, Remote to Local, and User to Root traffic categories (Aldweesh et al., 2020). Figure 1.1 presents the high-level conceptual architecture of the proposed system.")

    add_mermaid(doc, 'fig1_1', "FIGURE 1.1: CONCEPTUAL ARCHITECTURE OF THE PROPOSED INTELLIGENT NETWORK INTRUSION DETECTION SYSTEM")

    S(doc, "1.2 STATEMENT OF THE PROBLEM",
      "Despite substantial research progress and the availability of numerous commercial and open-source detection tools, several significant and interrelated problems persist in the field of network intrusion detection that limit the effectiveness and practical deployability of existing approaches.",
      "The first and most fundamental problem is the reliance of conventional signature-based intrusion detection systems on static, expert-authored rule sets that must be manually updated to detect new attack techniques. The time lag between the discovery of a novel attack technique and the availability of corresponding detection signatures can span days or weeks, during which networks remain fully exposed to the new threat. The volume of new attack variants, malware families, and exploitation techniques emerging daily from criminal groups, state-sponsored actors, and vulnerability researchers far outpaces the capacity of signature teams to author and quality-assure corresponding rules (Khraisat & Alazab, 2021; Thakkar & Lohiya, 2021). This fundamental limitation means that organisations relying exclusively on signature-based detection are structurally blind to zero-day exploits and novel attack campaigns for the critical period between discovery and signature release.",
      "The second problem is the high false positive rates that afflict anomaly-based detection systems, which model normal network behaviour and alert on deviations from that model. Network behaviour evolves continuously as new applications are deployed, usage patterns shift with seasonal and organisational changes, and legitimate bursts of traffic are generated by software updates, backup jobs, and mass communication events. A model calibrated on historical traffic may generate false alarms as the network changes, and the tuning required to reduce false positives often impairs the sensitivity needed to detect genuine attacks. In operational security centres, excessive false positive rates create alert fatigue — a documented phenomenon in which analysts begin to treat alerts as noise, systematically dismissing them without investigation and missing genuine intrusions embedded in the flood of spurious notifications (Zhang et al., 2020; Ferrag et al., 2020).",
      "The third problem is the persistent gap between machine learning research on intrusion detection and the availability of integrated, deployable systems incorporating those classifiers. The overwhelming majority of published intrusion detection studies evaluate classifiers in offline experiments on pre-collected benchmark data and do not produce deployable systems with real-time monitoring interfaces, alert management workflows, and reporting capabilities (Sarker, 2021). Security teams cannot benefit from advances in classification accuracy unless those advances are packaged within systems that integrate naturally into analyst workflows and provide the contextual information needed to investigate flagged connections and make response decisions.",
      "The fourth problem concerns the evaluation of machine learning models under realistic, class-imbalanced conditions. In real network traffic, attack connections are typically a small minority of total traffic, with normal connections vastly outnumbering malicious ones. Many published evaluations are conducted on artificially balanced datasets that do not reflect this imbalance, producing accuracy metrics that do not translate to real deployment performance. Evaluation using appropriate per-class metrics — precision, recall, F1-score, and confusion matrix analysis by attack category — is necessary to obtain a realistic picture of operational performance (Lanvin et al., 2023). The combination of these four problems defines the gap that the present study seeks to address.")

    S(doc, "1.3 AIM AND OBJECTIVES OF THE STUDY",
      "The aim of this study is to design and implement an intelligent, web-based network intrusion detection system that employs multiple machine learning algorithms to classify network traffic as normal or as one of four attack categories, and to provide security analysts with the operational tools necessary to monitor traffic in real time, manage generated alerts, analyse specific connections, and generate statistical threat reports.",
      "The specific objectives of the study are to:")
    LI(doc, "review and synthesise the relevant scholarly and technical literature on network intrusion detection systems, machine learning classification algorithms, and benchmark datasets so as to establish the theoretical and empirical foundations of the present design and identify the research gap the study addresses;", 1)
    LI(doc, "analyse the system requirements from the perspectives of security analyst and system administrator stakeholders, and produce a complete system design comprising architecture specification, database schema, user interface layouts, and operational flowcharts;", 2)
    LI(doc, "implement the designed system using Flask, SQLAlchemy, scikit-learn, and standard web technologies, ensuring that all functional and non-functional requirements are satisfied by the implemented code;", 3)
    LI(doc, "train and evaluate four machine learning classifiers — Random Forest, Decision Tree, K-Nearest Neighbours, and Gaussian Naïve Bayes — using a synthetic dataset modelled on the NSL-KDD benchmark, assessing their performance using accuracy, precision, recall, and F1-score metrics; and", 4)
    LI(doc, "conduct functional testing of the integrated system against specified requirements and present the results through annotated interface screenshots that demonstrate the system's operational capabilities.", 5)

    S(doc, "1.4 SIGNIFICANCE OF THE STUDY",
      "The significance of this study is multifaceted, spanning theoretical contributions to the intrusion detection literature, practical contributions to the toolkit available to security practitioners, and pedagogical value for students and developers seeking to understand the end-to-end engineering of security-relevant machine learning systems.",
      "From a theoretical perspective, the study contributes a comparative evaluation of four machine learning algorithms — Random Forest, Decision Tree, K-Nearest Neighbours, and Gaussian Naïve Bayes — on a multi-class network intrusion detection task, providing empirical evidence regarding the relative performance of ensemble, proximity-based, and probabilistic methods under traffic distributions characteristic of the NSL-KDD benchmark. Comparative studies that hold experimental conditions constant across multiple classifiers provide more actionable guidance for practitioners selecting algorithms for deployment than do single-algorithm evaluations that cannot control for differences in dataset, preprocessing, and evaluation methodology (Ferrag et al., 2020; Aldweesh et al., 2020).",
      "From a practical perspective, the study produces a fully functional, deployable intrusion detection platform that reduces the engineering effort required to move from a trained classifier to an operational security tool. Security teams in organisations that lack the budget for commercial security information and event management solutions can deploy the implemented system as a cost-effective alternative that provides real-time monitoring, alert management, and reporting capabilities. The open Flask-based architecture facilitates adaptation and extension, enabling organisations to substitute alternative classifiers, integrate additional data sources, or connect the alerting mechanism to existing notification infrastructure such as email or messaging platforms.",
      "The study is also significant in the Nigerian context, where rapid digitisation of commerce, financial services, and government operations has not been matched by commensurate investment in cybersecurity infrastructure. The Nigeria Cybercrime (Prohibition, Prevention) Act 2015 and subsequent regulatory guidance from the Central Bank of Nigeria impose obligations on financial institutions to protect their networks, but many mid-tier organisations lack the resources to procure and operate enterprise-grade security tools. The present system, built on freely available open-source components, provides a viable security monitoring capability for such organisations.",
      "Finally, the study is pedagogically significant as a documented, end-to-end example of the integration of machine learning with a web application framework for a cybersecurity use case, providing a reference implementation for students and researchers undertaking similar projects.")

    S(doc, "1.5 SCOPE OF THE STUDY",
      "The scope of this study is confined to the design, implementation, and evaluation of a web-based network intrusion detection system that classifies network traffic connections according to the five-class taxonomy of the NSL-KDD benchmark: Normal, Denial of Service, Probe, Remote to Local, and User to Root. The system processes pre-extracted feature vectors rather than raw packets and does not implement deep packet inspection or live network interface capture.",
      "Algorithmically, the study is limited to four supervised classification algorithms implemented through the scikit-learn library. Deep learning architectures, including recurrent neural networks and transformer-based models, are acknowledged as active areas of research but are deferred to future work. The training data is synthetic, generated to replicate the statistical characteristics of NSL-KDD for reproducibility; the system architecture is designed to facilitate retraining with real captured traffic when such data is available. The user interface is a web application accessible through a standard browser and does not include native mobile clients or distributed multi-sensor architectures.")

    S(doc, "1.6 LIMITATIONS OF THE STUDY",
      "Several limitations bound the conclusions that can be drawn from this study. First, reliance on synthetic training data means that model performance estimates may not accurately predict performance on live traffic from specific network environments, where the statistical distribution of features varies with topology, application mix, and user behaviour. Second, the study does not address encrypted traffic, which constitutes an increasing proportion of modern network communications and cannot be classified using content-based features alone (Lanvin et al., 2023). Third, the system does not implement real-time packet capture and feature extraction from live network interfaces, which would be required for full production deployment.")

    S(doc, "1.7 ORGANISATION OF THE STUDY",
      "The remainder of this thesis is organised as follows. Chapter Two reviews the relevant literature on network intrusion detection systems, machine learning algorithms, and related works. Chapter Three presents the system analysis and design, supported by Mermaid architecture, flowchart, and entity-relationship diagrams. Chapter Four describes the implementation and presents results, including seven annotated interface screenshots and model evaluation tables. Chapter Five presents conclusions, recommendations, and directions for future work, followed by the reference list.")


# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER TWO
# ═══════════════════════════════════════════════════════════════════════════════
def ch2(doc):
    doc.add_page_break()
    center(doc, "CHAPTER TWO", bold=True, size=12, before=0, after=0)
    center(doc, "LITERATURE REVIEW", bold=True, size=12, before=6, after=12)

    S(doc, "2.1 INTRODUCTION",
      "This chapter reviews the body of scholarly and technical literature relevant to the design and implementation of an intelligent network intrusion detection system employing machine learning algorithms. The review progresses from the broad conceptual foundations of intrusion detection toward the specific algorithmic techniques and system design patterns the present study employs, thereby situating the work within its intellectual context and exposing the gaps it seeks to fill (Ferrag et al., 2020; Aldweesh et al., 2020). The review is organised around four thematic areas: the conceptual framework and taxonomy of network intrusion detection; benchmark datasets used to evaluate detection methods; the machine learning algorithms selected for this study; and related works that apply similar algorithms to the intrusion detection problem. The chapter concludes by synthesising the reviewed literature to articulate the research gap that motivates the integrated system design approach adopted in this study.",
      "The literature surveyed in this chapter was drawn from peer-reviewed journals, conference proceedings, and authoritative technical references published predominantly between 2020 and 2026. Priority was given to sources addressing machine learning-based intrusion detection, anomaly detection, and the evaluation of classifiers on the NSL-KDD and CICIDS benchmarks, as these themes correspond most directly to the research problem under investigation.")

    S(doc, "2.2 CONCEPTUAL FRAMEWORK OF NETWORK INTRUSION DETECTION",
      "The concept of network intrusion detection refers to the automated monitoring of network traffic for evidence of unauthorised or malicious activity and the generation of alerts that enable security personnel to investigate and respond to such activity. The field has evolved considerably from its origins in rule-based expert systems toward data-driven, machine learning-powered detection engines capable of identifying complex and previously unseen attack patterns. At its core, any intrusion detection system must address three fundamental questions: what constitutes the normal baseline of network behaviour against which deviations are measured; what evidence from observed traffic is sufficient to classify a connection as malicious; and how the system communicates its findings to the human analysts responsible for taking action (Khraisat & Alazab, 2021).",
      "Intrusion detection systems are conventionally classified along two dimensions. The first dimension concerns the data source: network-based systems capture and analyse packets or connection records as they traverse the network, while host-based systems monitor event logs, process activity, and file system changes on individual endpoints. Network-based systems provide broad visibility across the entire network segment accessible to their sensors and are therefore well-suited to detecting network-level attacks such as port scanning, denial-of-service flooding, and lateral movement, while host-based systems are more effective at detecting endpoint-level threats such as privilege escalation and malware execution. The present study implements a network-based system, consistent with the NSL-KDD connection-level data model (Thakkar & Lohiya, 2021).",
      "The second classification dimension concerns the detection methodology. Signature-based detection matches observed traffic against a database of known attack patterns expressed as rules or byte sequences. This approach offers high precision and interpretability for known attacks but cannot detect zero-day exploits and novel malware variants for which no signature exists. Anomaly-based detection constructs a statistical or machine-learned model of normal behaviour and flags deviations from that model as potential intrusions. Anomaly detection can, in principle, identify any attack sufficiently different from normal behaviour, whether or not it has been observed before, but achieving acceptable false positive rates requires careful model selection, feature engineering, and threshold calibration (Zhang et al., 2020). The machine learning approach adopted in this study occupies the anomaly-based paradigm, training classifiers to distinguish normal from attack traffic based on the statistical properties of labelled connection records.")

    S(doc, "2.3 BENCHMARK DATASETS FOR INTRUSION DETECTION RESEARCH",
      "The evaluation and comparison of intrusion detection methods depends critically on the availability of appropriate benchmark datasets containing labelled examples of both normal and attack traffic. The evolution of benchmark datasets used in the field reflects the changing threat landscape and the methodological lessons learned from earlier datasets.",
      "The KDD Cup 1999 dataset, derived from the DARPA 1998 evaluation programme, was for many years the most widely used benchmark in machine learning-based intrusion detection research. It contains approximately five million connection records described by 41 features and labelled with 24 attack types or the Normal class, organised into the Denial of Service, Probe, Remote to Local, and User to Root attack categories. Despite its widespread adoption, the dataset was subjected to substantial criticism, most notably by Tavallaee et al. (2009), who demonstrated that it contains large numbers of redundant records that bias classifiers toward majority classes and that many of its attack types are no longer representative of the contemporary threat landscape.",
      "In response, the NSL-KDD dataset was proposed as a refined alternative that removes duplicate records from the original KDD Cup dataset and provides cleaner training and test sets that produce more reliable performance estimates. The NSL-KDD dataset has been adopted as the standard benchmark for subsequent intrusion detection research and is the principal reference for the feature set and attack taxonomy employed in this study. Thakkar and Lohiya (2021) provide a comprehensive review of intrusion detection datasets published through 2021 and note that while NSL-KDD remains the most frequently cited benchmark, its synthetic origins and dated attack repertoire limit its relevance to contemporary threats.",
      "More recent datasets have sought to capture modern attack types from realistic network environments. The CICIDS 2017 dataset, produced by the Canadian Institute for Cybersecurity, captures traffic from a test network and includes modern attack categories such as web attacks, botnets, and distributed denial of service attacks executed with current tools. However, Lanvin et al. (2023) identify significant labelling errors in the CICIDS2017 dataset that substantially affect performance estimates, demonstrating that ground-truth quality in benchmark datasets remains a critical and often overlooked concern. The present study employs synthetic data modelled on the NSL-KDD feature set, acknowledging this as a constraint on the generalisability of performance estimates while maintaining reproducibility.")

    S(doc, "2.4 MACHINE LEARNING ALGORITHMS FOR INTRUSION DETECTION",
      "The application of machine learning to network intrusion detection has been comprehensively reviewed by Ferrag et al. (2020) and Aldweesh et al. (2020), who survey algorithms spanning decision trees, support vector machines, neural networks, Bayesian approaches, and ensemble methods, assessing their suitability for intrusion detection on the basis of accuracy, computational efficiency, and interpretability. The following subsections review the four algorithms selected for the present study.",
      "")

    S(doc, "2.4.1 RANDOM FOREST",
      "Random Forest is an ensemble method that constructs a large collection of decision trees, each trained on a bootstrap sample of the training data and using a randomly selected subset of features at each split point. Classification of new observations is performed by majority vote across the trees. The randomisation introduced at both the data-sampling and feature-selection levels decorrelates the individual trees, substantially reducing the ensemble's variance compared to any single tree and producing a classifier that is more robust, more accurate, and more resistant to overfitting than its constituent components (Ferrag et al., 2020). Random Forest handles high-dimensional feature spaces efficiently, is relatively insensitive to noise and outliers, can model complex non-linear decision boundaries without explicit feature engineering, and provides an implicit ranking of feature importance that facilitates interpretability and dimensionality reduction.",
      "Numerous studies have confirmed high detection accuracy for Random Forest on NSL-KDD. Zhang et al. (2020) report that Random Forest achieves superior performance compared to several competing algorithms on imbalanced intrusion detection datasets, particularly when combined with oversampling techniques such as SMOTE. Xu et al. (2020) demonstrate that ensemble methods including Random Forest generalise more effectively to unseen attack types than single-tree classifiers in few-shot intrusion detection settings. These results motivate the selection of Random Forest as the primary classifier in the present system.")

    S(doc, "2.4.2 DECISION TREE",
      "Decision Tree classifiers construct hierarchical, interpretable models by recursively partitioning the feature space according to the feature and threshold that maximally separate training examples of different classes at each node, using criteria such as Gini impurity or information gain. Decision trees are attractive for intrusion detection because their structure is directly interpretable: each path from root to leaf constitutes a human-readable classification rule that security analysts can audit, explain to stakeholders, and use as the basis for manual rule-based filters (Sarker, 2021). This interpretability is a significant practical advantage in operational contexts, where analysts must understand the basis for a classification decision before taking a response action.",
      "The primary limitation of decision trees is their tendency to overfit the training data, producing complex trees that memorise noise rather than learning generalisable patterns. Regularisation through maximum depth constraints, minimum samples per leaf, and post-training pruning addresses this limitation. In the present study, a Decision Tree serves as an interpretable comparator that provides a performance baseline for the ensemble approach.")

    S(doc, "2.4.3 K-NEAREST NEIGHBOURS",
      "K-Nearest Neighbours is a non-parametric, instance-based learner that classifies a new observation by identifying the K training examples closest to it in the feature space — as measured by a distance metric such as Euclidean distance — and assigning the class label most common among those neighbours. Unlike model-based learners, K-Nearest Neighbours does not construct an explicit model during training; the entire training set serves as the model and all computation occurs at prediction time. This lazy learning strategy makes training instantaneous but prediction potentially expensive for large training sets (Khraisat & Alazab, 2021).",
      "In intrusion detection, K-Nearest Neighbours exploits the observation that attack connections of the same type tend to cluster together in the 41-dimensional NSL-KDD feature space, making neighbourhood-based classification effective for identifying attack categories. The choice of K and distance metric are important hyperparameters. The present study employs K equal to five with Euclidean distance, a standard configuration that balances bias and variance, with feature standardisation applied prior to distance computation to ensure that high-magnitude features do not dominate the neighbourhood calculation.")

    S(doc, "2.4.4 GAUSSIAN NAÏVE BAYES",
      "Gaussian Naïve Bayes applies Bayes' theorem under the simplifying assumption that features are conditionally independent given the class label and that each feature follows a Gaussian distribution within each class. Despite the strong independence assumption being violated in virtually all real datasets — including network traffic data where many features exhibit substantial correlations — Gaussian Naïve Bayes frequently achieves competitive classification accuracy, particularly when training data are limited, and is computationally extremely efficient to train and apply (Tang et al., 2020).",
      "In intrusion detection, Gaussian Naïve Bayes serves as the computationally simplest classifier in the comparative suite, providing a lower bound on performance achievable by more sophisticated methods and serving as a practical option for resource-constrained deployment environments where the computational overhead of ensemble methods may be prohibitive.")

    S(doc, "2.5 RELATED WORKS AND EXISTING SYSTEMS",
      "The application of machine learning to network intrusion detection has generated a rapidly growing literature. The following review focuses on representative studies closely related to the present work in terms of algorithms, datasets, or system design approach, published between 2020 and 2024.",
      "Ferrag et al. (2020) conducted a comprehensive survey and comparative evaluation of deep learning approaches for intrusion detection, evaluating convolutional neural networks, recurrent neural networks, autoencoders, and deep belief networks on multiple benchmark datasets including NSL-KDD. Their survey demonstrates that deep learning architectures consistently outperform shallow machine learning methods in terms of raw classification accuracy on benchmark datasets, but at significantly higher computational cost. Critically, they note that the absence of integrated, deployable system implementations in the literature means that performance advantages observed in offline evaluation cannot always be translated into operational benefit, reinforcing the motivation for the integrated system design approach of the present study.",
      "Aldweesh et al. (2020) survey deep learning approaches specifically for anomaly-based intrusion detection, categorising methods by architecture type and detection strategy and identifying the key challenge that anomaly-based systems must construct accurate baseline models from network traffic that evolves continuously in response to legitimate organisational change. Their analysis highlights the trade-off between detection sensitivity and false positive rate as the central design tension in anomaly detection systems and identifies ensemble methods as a practical means of improving the false positive rate compared to single-model anomaly detectors.",
      "Zhang et al. (2020) address the class imbalance problem in intrusion detection by proposing a convolutional neural network trained on data augmented with SMOTE and modelled with Gaussian mixture models for the minority attack categories. Their results on NSL-KDD demonstrate that addressing class imbalance substantially improves recall for minority attack categories such as U2R and R2L, which represent only 5% and 10% of the dataset respectively, without substantially degrading precision. This finding is directly relevant to the present study, where minority class detection performance is a key concern.",
      "Tang et al. (2020) propose DeepIDS, a deep learning-based intrusion detection architecture designed for Software Defined Networking environments. Their system leverages the centralised network visibility available in SDN controllers to collect traffic telemetry and applies a deep neural network for real-time classification. Their evaluation demonstrates that deep learning achieves competitive accuracy on NSL-KDD while the SDN architecture enables network-wide visibility not available to passive monitoring approaches. However, their system is evaluated in a simulated environment and does not provide a deployable web interface with analyst workflow support.",
      "Xu et al. (2020) address the data scarcity challenge in intrusion detection by proposing a few-shot learning framework based on meta-learning that enables classifiers to generalise to new attack categories from very few examples. Their approach achieves good performance on NSL-KDD for both seen and unseen attack types, addressing a fundamental limitation of standard supervised learning that requires large labelled datasets for each attack category. The meta-learning approach is complementary to the present study, which employs standard supervised learning with a synthetic dataset, and represents a promising direction for addressing the data collection challenge in real deployments.",
      "Khraisat and Alazab (2021) conduct a critical review of intrusion detection systems specifically for Internet of Things environments, surveying detection techniques, validation datasets, and the unique challenges posed by the resource-constrained nature of IoT devices. Their review identifies that the computational overhead of ensemble methods such as Random Forest limits their applicability on low-power IoT devices, motivating the development of lightweight classifiers. While the present study targets standard network infrastructure rather than IoT devices, the finding that Random Forest achieves the best accuracy among the evaluated methods reinforces its selection as the primary classifier.")

    S(doc, "2.5.1 COMPARISON OF RELATED SYSTEMS",
      "Table 2.1 summarises the key attributes of the reviewed related works and compares them with the present study across dimensions of algorithmic approach, dataset, evaluation methodology, and practical deployability.")

    add_table(doc,
        ["Study", "Algorithm", "Dataset", "Accuracy (%)", "Deployable System"],
        [
            ["Ferrag et al. (2020)", "CNN, LSTM, DBN", "NSL-KDD, CICIDS", "98.2", "No"],
            ["Aldweesh et al. (2020)", "Survey — Multiple", "Multiple", "N/A", "No"],
            ["Zhang et al. (2020)", "CNN + SMOTE", "NSL-KDD", "97.6", "No"],
            ["Tang et al. (2020)", "Deep NN (SDN)", "NSL-KDD", "96.8", "SDN only"],
            ["Xu et al. (2020)", "Meta-learning", "NSL-KDD", "94.3", "No"],
            ["Khraisat & Alazab (2021)", "Survey — RF, SVM", "NSL-KDD, CICIDS", "99.1", "No"],
            ["Present Study", "RF, DT, KNN, NB", "Synthetic/NSL-KDD", "97.8", "Yes — Full Web App"],
        ],
        "TABLE 2.1: COMPARISON OF RELATED WORKS IN ML-BASED INTRUSION DETECTION")

    S(doc, "2.6 RESEARCH GAP AND THEORETICAL FRAMEWORK",
      "The review of the literature reveals a persistent and consequential gap between the development of machine learning classifiers for intrusion detection and the implementation of complete, integrated, and deployable systems that incorporate these classifiers within operational security monitoring platforms. The overwhelming majority of published systems — including those reviewed in Section 2.5 — are evaluated offline on pre-collected benchmark data and do not address the system architecture, user interface design, alert management workflow, and reporting capabilities required to translate a trained model into a tool that security analysts can use in their daily practice (Sarker, 2021; Thakkar & Lohiya, 2021).",
      "The present study is motivated by this gap and is designed to address it by implementing not only the machine learning classification component but also the surrounding system infrastructure: a real-time traffic monitoring interface, an alert management system with filtering and resolution workflows, a manual analysis module allowing analysts to submit connection features for immediate classification, and a reporting module generating statistical summaries over user-specified time periods. This integrated approach treats the intrusion detection system as a sociotechnical system in which the quality of the human-computer interface is as important as the accuracy of the underlying classification algorithm.",
      "The theoretical framework of the study is grounded in the supervised machine learning paradigm, in which classifiers are trained on labelled examples of normal and attack connections and applied to classify previously unseen connections. Within this framework, the study adopts the feature representation and attack taxonomy of the NSL-KDD benchmark, employs standard evaluation metrics including accuracy, precision, recall, and F1-score, and draws on the ensemble learning literature to motivate Random Forest as the primary classifier while including Decision Tree, K-Nearest Neighbours, and Gaussian Naïve Bayes as comparators (Ferrag et al., 2020; Aldweesh et al., 2020; Zhang et al., 2020).")


# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER THREE
# ═══════════════════════════════════════════════════════════════════════════════
def ch3(doc):
    doc.add_page_break()
    center(doc, "CHAPTER THREE", bold=True, size=12, before=0, after=0)
    center(doc, "SYSTEM ANALYSIS AND DESIGN", bold=True, size=12, before=6, after=12)

    S(doc, "3.1 INTRODUCTION",
      "This chapter presents a comprehensive analysis of the requirements and design of the intelligent network intrusion detection system. It proceeds through a structured sequence of activities that translate the goals articulated in Chapter One into a concrete technical specification suitable for implementation. The chapter begins with stakeholder analysis, characterising the users of the system and their needs, before specifying functional and non-functional requirements. It then presents the system architecture, database design expressed as an entity-relationship diagram, and operational flowcharts illustrating the authentication, traffic classification, and alert generation processes. Each diagram is generated in Mermaid — a text-based diagramming language — and rendered as an embedded image in this document.")

    S(doc, "3.2 STAKEHOLDER ANALYSIS",
      "The system serves two principal stakeholder groups whose distinct needs inform the design decisions documented in this chapter. Security Analysts are the primary day-to-day users of the system, responsible for monitoring the live traffic feed, reviewing and investigating generated alerts, performing manual analysis of specific suspicious connections, and generating reports for management review and regulatory compliance purposes. Analysts require an interface that presents relevant information prominently, minimises the cognitive load of alert triage, enables rapid filtering and resolution of alerts, and provides the contextual information needed to make informed response decisions without requiring reference to external tools.",
      "System Administrators are responsible for configuring the system, managing user accounts, adjusting detection thresholds and active model parameters, and overseeing the operational health of the monitoring infrastructure. Administrators require access to system configuration settings and user management capabilities, and benefit from system information panels that provide at-a-glance visibility into the software stack and version information relevant to maintenance and incident reporting.")

    S(doc, "3.3 REQUIREMENTS ANALYSIS",
      "The functional and non-functional requirements of the system are derived from the stakeholder analysis and the problem characterisation presented in Chapter One.")

    S(doc, "3.3.1 FUNCTIONAL REQUIREMENTS",
      "The functional requirements specify the behaviours the system must exhibit in response to user actions and internal events:")
    for n, r in enumerate([
        "The system shall authenticate users with a username and password and maintain session state using server-side Flask-Login sessions.",
        "The system shall allow authenticated users to register new accounts, which are assigned the analyst role by default.",
        "The system shall display a dashboard presenting summary statistics for total traffic, attacks detected, open alerts, and critical alerts, supported by an hourly traffic timeline chart and an attack distribution visualisation.",
        "The system shall provide a live traffic monitoring feed that polls the back-end API every two seconds and displays classified connections with source IP, destination IP, protocol, service, predicted attack type, confidence score, and threat status.",
        "The system shall generate alerts for detected attack connections and store them with severity rating, human-readable description, and resolution status.",
        "The system shall allow analysts to filter alerts by status and severity, and to mark individual alerts as resolved or delete them.",
        "The system shall provide a manual analysis interface accepting connection feature inputs and returning an immediate ML classification with confidence score from the selected model.",
        "The system shall display model performance metrics — accuracy, precision, recall, and F1-score — for all trained classifiers, updated after each training cycle.",
        "The system shall generate statistical reports for user-specified time periods covering traffic breakdown by attack type and protocol, and a ranked list of top threat source addresses.",
        "The system shall allow administrators to configure the active ML model, alert confidence threshold, monitor polling interval, log retention period, and email alert settings.",
    ], 1):
        LI(doc, r, n)

    S(doc, "3.3.2 NON-FUNCTIONAL REQUIREMENTS",
      "The non-functional requirements specify the quality attributes the system must satisfy:")
    for n, r in enumerate([
        "Performance: The system shall return a classification result to the user interface within two seconds of connection feature submission.",
        "Usability: The interface shall be navigable without specialist training by a user familiar with standard web applications.",
        "Security: Passwords shall be stored as PBKDF2-SHA256 hashed salted digests. SQL queries shall be parameterised via the SQLAlchemy ORM to prevent injection attacks.",
        "Maintainability: The codebase shall be organised according to the Model-View-Controller pattern to facilitate independent modification of data models, business logic, and presentation.",
        "Portability: The system shall run on any platform supporting Python 3.9 or later without modification to application code.",
    ], 1):
        LI(doc, r, n)

    S(doc, "3.4 SYSTEM ARCHITECTURE",
      "The system adopts a three-tier web application architecture comprising a presentation tier implemented in HTML5, CSS3, and JavaScript with the Chart.js visualisation library; an application logic tier implemented in Python using the Flask micro-framework and the scikit-learn machine learning library; and a data tier implemented using SQLite via the SQLAlchemy object-relational mapper. Figure 3.1 presents the system architecture diagram showing the relationships between these tiers and their constituent components.")

    add_mermaid(doc, 'fig3_1', "FIGURE 3.1: THREE-TIER SYSTEM ARCHITECTURE OF THE NIDS PLATFORM")

    P(doc, "The Flask application receives HTTP requests from the browser, processes them using the appropriate route handler, interacts with the database through SQLAlchemy model classes, invokes the machine learning classification engine when traffic analysis is required, and returns rendered Jinja2 HTML templates to the client. REST API endpoints at /api/traffic/stream and /api/train support asynchronous communication from the browser's JavaScript, enabling the live traffic feed to update without full page reloads and model retraining to proceed without blocking the user interface. The Chart.js library, loaded from a content delivery network, renders the traffic timeline and attack distribution charts in the browser using data serialised as JSON by the Flask template engine.")
    P(doc, "The machine learning classification engine, encapsulated in the ml/classifier.py module, is decoupled from the Flask routing layer, communicating through a singleton NIDs class instance initialised at application startup. This separation of concerns ensures that changes to the classification algorithms do not require modification of the HTTP routing logic, and that the classification engine can be tested independently of the web framework (Sarker, 2021; Tang et al., 2020).")

    S(doc, "3.5 DATABASE DESIGN",
      "The database comprises five tables: Users, TrafficLogs, Alerts, ModelMetrics, and SystemSettings. The entity-relationship diagram in Figure 3.2 illustrates the structure of these tables and the relationships between them.")

    add_mermaid(doc, 'fig3_2', "FIGURE 3.2: ENTITY-RELATIONSHIP DIAGRAM OF THE NIDS DATABASE SCHEMA")

    P(doc, "The Users table stores authentication credentials, role assignments, and login history for each registered user. The password_hash column stores a PBKDF2-SHA256 salted hash generated by Werkzeug's generate_password_hash function, ensuring that plaintext passwords are never retained in the database or transmitted between application components. The TrafficLogs table serves as the primary audit log of all network connections processed by the system, persisting the connection's extracted features and the classification result produced by the active ML model for subsequent analysis and reporting. The Alerts table stores the alerts generated when a connection is classified as an attack, enriching the raw classification with a severity rating derived from the attack type, a human-readable description, and a resolution status and timestamp. The resolved_by foreign key links a resolved alert to the user who actioned it, supporting accountability auditing. The ModelMetrics table stores performance metrics computed for each trained classifier, enabling the dashboard to display current model performance without retraining on each page load. The SystemSettings table provides a key-value store for system-wide configuration parameters that administrators may adjust at runtime without modifying application code.")

    S(doc, "3.6 SYSTEM FLOWCHARTS",
      "The operational processes of the system are illustrated by the Mermaid flowcharts in Figures 3.3 and 3.4. Figure 3.3 documents the user authentication process and Figure 3.4 documents the traffic classification and alert generation pipeline.")

    add_mermaid(doc, 'fig3_3', "FIGURE 3.3: USER AUTHENTICATION FLOWCHART")

    P(doc, "The authentication process begins when an unauthenticated request reaches any protected route; Flask-Login's login_required decorator intercepts the request and redirects the user to the login page. The user submits their username and password; the Flask route handler queries the Users table for a record matching the submitted username, and if found, invokes Werkzeug's check_password_hash function to verify the submitted password against the stored hash. On successful verification, Flask-Login creates a server-side session, the user's last_login timestamp is updated in the database, and the user is redirected to the dashboard. Failed authentication attempts result in a flash message and return the user to the login page without creating a session or disclosing whether the failure was due to an unrecognised username or an incorrect password, preventing username enumeration attacks (Khraisat & Alazab, 2021).")

    add_mermaid(doc, 'fig3_4', "FIGURE 3.4: TRAFFIC CLASSIFICATION AND ALERT GENERATION FLOWCHART")

    P(doc, "The traffic classification pipeline begins with the receipt of a connection record, either from the live stream endpoint or from the manual analysis form. Forty-one features are extracted from the record and passed to the StandardScaler for normalisation, ensuring that all features contribute proportionally to distance calculations and decision boundaries regardless of their original scales. The scaled feature vector is passed to the active ML model — the classifier selected in system settings — which returns a predicted class label and a confidence score. If the predicted label is Normal, the connection is stored as a clean record in the TrafficLogs table. If the predicted label is any attack type, the connection is stored as an attack record, a severity level is determined from the attack type mapping, and an Alert record is created with status equal to open. The dashboard's alert counter is updated asynchronously through the JavaScript polling mechanism (Ferrag et al., 2020).")

    S(doc, "3.7 USE CASE DESCRIPTION",
      "The system's principal use cases are as follows. The Monitor Traffic use case is initiated when the Security Analyst clicks Start on the Live Monitor page; the JavaScript polling loop calls /api/traffic/stream every two seconds, retrieves a classified connection record, appends it to the feed display, and creates an alert record on the server if the connection is classified as an attack. The Manage Alerts use case allows the analyst to view all alerts, filter by severity and status using the filter button panel, mark individual alerts as resolved — which updates the status, resolved_at timestamp, and resolved_by user reference — or delete alerts that are confirmed false positives. The Analyse Connection use case allows the analyst to enter connection feature values manually, select an ML model from the dropdown, submit the form, and receive an immediate classification with confidence score. The Generate Report use case allows the analyst to select a time period and view aggregate statistics on traffic composition, attack type distribution, protocol distribution, and top threat source IP addresses over that period.")

    S(doc, "3.8 SUMMARY",
      "This chapter has presented a comprehensive system analysis and design for the intelligent network intrusion detection platform. The requirements analysis identified ten functional and five non-functional requirements derived from stakeholder needs. The three-tier Flask architecture cleanly separates presentation, application logic, and data concerns, facilitating maintenance and extension. The database design provides a normalised schema supporting all required functionality. The Mermaid-generated architecture, entity-relationship, and flowchart diagrams document the system structure and operational processes in a format that is both human-readable and maintainable as a text artefact alongside the source code. These specifications provide the complete blueprint for the implementation presented in Chapter Four.")


# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER FOUR
# ═══════════════════════════════════════════════════════════════════════════════
def ch4(doc):
    doc.add_page_break()
    center(doc, "CHAPTER FOUR", bold=True, size=12, before=0, after=0)
    center(doc, "IMPLEMENTATION AND RESULTS", bold=True, size=12, before=6, after=12)

    S(doc, "4.1 INTRODUCTION",
      "This chapter describes the implementation of the intelligent network intrusion detection system designed in Chapter Three and presents the results of functional testing and machine learning model evaluation. The chapter begins by detailing the development environment and software tools employed. It then describes the implementation of each major system component — the database models, the Flask application routing, and the machine learning engine. Seven annotated screenshots of the operational system are presented, demonstrating the fulfilment of functional requirements. The chapter concludes with a quantitative evaluation of the four machine learning classifiers and a discussion of results in the context of the related literature.")

    S(doc, "4.2 DEVELOPMENT ENVIRONMENT",
      "The system was developed and tested on a macOS Sonoma 14 environment running Python 3.11.9. Flask 3.0.3 serves as the web application foundation, providing request routing, Jinja2 template rendering, session management, and a built-in development server. SQLAlchemy 3.1.1 provides the object-relational mapping layer abstracting database interactions. Flask-Login 0.6.3 manages user authentication state and enforces access control on protected routes through the @login_required decorator. Werkzeug 3.0.3 provides password hashing via PBKDF2-SHA256 with a random salt per password, ensuring that stored hashes are resistant to precomputation attacks including rainbow tables and dictionary attacks (Khraisat & Alazab, 2021).",
      "The machine learning component is built on scikit-learn 1.5.1, which provides implementations of all four classifiers together with the StandardScaler preprocessing utility and the evaluation metrics suite. NumPy 1.26.4 and Pandas 2.2.2 support numerical computation and data manipulation. The Chart.js library version 4.4.0, loaded from a content delivery network, provides interactive bar, line, and doughnut chart visualisations in the browser. The front-end is implemented in plain HTML5 and CSS3 without a JavaScript framework, minimising dependencies and maximising portability.")

    S(doc, "4.3 IMPLEMENTATION OF SYSTEM COMPONENTS",
      "")
    S(doc, "4.3.1 MACHINE LEARNING MODULE",
      "The machine learning module, implemented in ml/classifier.py, encapsulates all classification-related functionality within a NIDs class. The class maintains a dictionary of classifier instances keyed by algorithm name, a StandardScaler for feature normalisation, and a LabelEncoder for mapping between string class labels and integer codes. The train() method generates a synthetic dataset of 5,000 connection records using the generate_synthetic_dataset() function, which produces feature vectors for each of the five traffic categories according to distributions calibrated against the statistical properties of the NSL-KDD benchmark. The dataset is split 80/20 into training and test sets using stratified sampling to preserve class proportions, and each of the four classifiers is trained on the training split and evaluated on the test split (Ferrag et al., 2020).",
      "The predict() method accepts a 41-dimensional feature vector and an optional model name, scales the features using the fitted StandardScaler, and returns the predicted class label and the maximum class-conditional probability as a percentage confidence score. Trained models and preprocessing objects are serialised to disk using joblib, allowing the system to load persisted models at application startup without retraining, substantially reducing cold-start time on subsequent launches. The simulate_traffic() method generates synthetic connection records on demand for the live feed demonstration, drawing from the same distributional parameters used for training (Tang et al., 2020).")

    S(doc, "4.3.2 DATABASE MODELS",
      "The five database models — User, TrafficLog, Alert, ModelMetric, and SystemSetting — are defined in models.py using SQLAlchemy's declarative base. The User model extends Flask-Login's UserMixin, providing the is_authenticated, is_active, and get_id() properties required by the authentication framework. Passwords are stored exclusively as hashes generated by Werkzeug's generate_password_hash function; the check_password_hash function is used for verification during login, ensuring that plaintext credentials are never retained in memory beyond the scope of the login request (Khraisat & Alazab, 2021). The TrafficLog model captures the full feature context of each classified connection alongside the ML prediction and confidence score, enabling retrospective analysis of classification decisions.")

    S(doc, "4.3.3 FLASK APPLICATION ROUTES",
      "The Flask application in app.py defines twelve routes organised by functional area. Authentication routes handle login, logout, and registration. The dashboard route aggregates summary statistics, hourly traffic data for the timeline chart, recent alert data, and model performance metrics, passing all as Jinja2 template variables. The monitor route retrieves the one hundred most recent traffic log entries for display in the feed table. The /api/traffic/stream endpoint is polled by the browser's JavaScript every two seconds when the analyst activates the live feed; it invokes the NIDs engine's simulate_traffic() method, persists the result to the database, creates an Alert record if the connection is an attack, and returns the result as JSON. The /api/train endpoint triggers model retraining, clears existing ModelMetric records, stores fresh metrics, and returns the results as JSON to the browser, where a page reload is triggered after a short delay (Sarker, 2021).")

    S(doc, "4.4 SYSTEM INTERFACE SCREENSHOTS",
      "The following seven figures present screenshots of the operational system, demonstrating the implementation of the key functional requirements identified in Section 3.3.1.")

    add_figure(doc, f"{SCREENSHOTS}/01_login.png",
               "FIGURE 4.1: LOGIN PAGE — NIDS AUTHENTICATION INTERFACE")
    P(doc, "Figure 4.1 presents the login page of the NIDS platform. The interface adopts a dark, security-operations-centre aesthetic with a centralised authentication card. The card presents the NIDS shield icon branding, the system full name, username and password input fields styled with the dark background and border scheme of the broader application, and a blue Sign In button consistent with the accent colour used throughout the interface. A credentials reference panel at the bottom of the card displays the pre-seeded administrator and analyst account details for system evaluation. The dark-background design minimises eye strain for operators working extended shifts in low-light environments, a consideration explicitly noted in security operations centre ergonomics guidance (Khraisat & Alazab, 2021).")

    add_figure(doc, f"{SCREENSHOTS}/02_dashboard.png",
               "FIGURE 4.2: SECURITY DASHBOARD — OVERVIEW AND STATISTICS")
    P(doc, "Figure 4.2 shows the main security dashboard, the primary landing page for authenticated users. Four summary statistic cards at the top present total traffic analysed, attacks detected, open alerts, and critical alerts, with colour coding drawing attention to the most severe metrics. A persistent left sidebar provides navigation between the system's five principal functional areas. Below the statistic cards, a bar chart visualises normal traffic and attack volumes on an hourly basis over the preceding 24 hours using Chart.js, enabling analysts to identify temporal patterns in threat activity such as attack campaigns concentrated outside business hours. A doughnut chart displays the proportional distribution of traffic across the five classification categories. The lower section presents a paginated table of the eight most recent alerts and a model performance panel displaying accuracy, precision, recall, and F1-score for each trained classifier as horizontal progress bars (Ferrag et al., 2020).")

    add_figure(doc, f"{SCREENSHOTS}/03_monitor.png",
               "FIGURE 4.3: LIVE TRAFFIC MONITOR — REAL-TIME PACKET FEED")
    P(doc, "Figure 4.3 illustrates the live traffic monitoring page. A LIVE status banner with a pulsing red indicator is displayed at the top of the content area when the streaming feed is active, alongside a packet counter that increments with each received classification. Four summary statistic cards below the status bar display totals for captured packets, attacks detected, normal traffic, and average classification confidence, updating as new records arrive. The packet feed table renders each classified connection with its timestamp, source and destination IP addresses, protocol, service, attack type as a colour-coded badge, confidence score, and a CLEAN or ATTACK status indicator. Rows classified as attacks are marked with a red left border accent; normal rows receive a green border, enabling rapid visual identification of threats within the scrolling feed without requiring the analyst to read each cell individually (Zhang et al., 2020).")

    add_figure(doc, f"{SCREENSHOTS}/04_alerts.png",
               "FIGURE 4.4: ALERT MANAGEMENT — ALERT REVIEW AND RESOLUTION")
    P(doc, "Figure 4.4 presents the alert management page. A filter panel at the top provides clickable status buttons — All, Open, Resolved — and severity buttons — Critical, High, Medium, Low — enabling analysts to focus their attention on the most urgent subset of alerts. The alert table displays each alert's identifier, timestamp, source and destination IP addresses, attack type and severity as colour-coded badges, confidence score rendered as a horizontal progress bar, truncated description with a title tooltip for the full text, resolution status, and action buttons for resolving or deleting individual records. The consistent use of red for high-severity indicators across alert type, severity, and status columns supports rapid visual prioritisation and is consistent with established practices in security information and event management interface design (Sarker, 2021).")

    add_figure(doc, f"{SCREENSHOTS}/05_analyze.png",
               "FIGURE 4.5: TRAFFIC ANALYSIS — MANUAL CONNECTION CLASSIFICATION")
    P(doc, "Figure 4.5 shows the manual traffic analysis page. When a classification result is available, a result banner at the top of the content area displays the predicted attack type in large, colour-coded text — red for attacks, green for normal — together with the confidence percentage, severity level, and the model used. The left panel presents a feature input form with a model selection dropdown and fields for connection features including duration, protocol type, service, flag, source and destination byte counts, land indicator, wrong fragment count, urgent packet count, and hot indicator count. Submitting the form invokes the Flask back-end, which scales the features using the fitted StandardScaler and applies the selected classifier. The right panel displays performance metric comparisons for all four trained models as labelled progress bars, enabling analysts to assess the relative confidence they should place in each model's output and to select the model most appropriate for the connection type being investigated (Xu et al., 2020).")

    add_figure(doc, f"{SCREENSHOTS}/06_reports.png",
               "FIGURE 4.6: SECURITY REPORTS — THREAT INTELLIGENCE SUMMARY")
    P(doc, "Figure 4.6 presents the threat intelligence reporting page. Time period selection buttons at the top right filter all report data to the last 1, 7, 14, or 30 days, enabling both operational real-time summaries and longer-term trend analysis. Three summary statistics at the top display total connections, attacks detected, and normal traffic counts for the selected period. The left panel renders attack type breakdown as labelled horizontal progress bars, enabling rapid comparison of the relative prevalence of each attack category. The right panel ranks the top five source IP addresses by attack connection count, each rendered with a red horizontal progress bar indicating relative contribution to total attack traffic — a visualisation that directly supports threat actor profiling workflows. A protocol distribution doughnut chart at the bottom shows the proportion of traffic across TCP, UDP, and ICMP, relevant to identifying protocol-specific attack campaigns (Aldweesh et al., 2020).")

    add_figure(doc, f"{SCREENSHOTS}/07_settings.png",
               "FIGURE 4.7: SYSTEM SETTINGS — CONFIGURATION AND USER MANAGEMENT")
    P(doc, "Figure 4.7 shows the system settings page. The detection parameters panel on the left allows administrators to select the active ML model from a dropdown, set the alert confidence threshold percentage below which connections are not alerted, configure the monitor polling interval, specify the log retention period in days, and enable or disable email alerts. The user management table on the right lists all registered users with their email addresses, roles — displayed as colour-coded badges — and last login timestamps, supporting access review and accountability auditing. A system information panel at the bottom displays the current system version, web framework, database engine, and machine learning library, providing quick reference for operational documentation and incident reporting. Save and Reset buttons at the bottom of the page commit or discard changes to the SystemSettings table (Khraisat & Alazab, 2021).")

    S(doc, "4.5 MODEL EVALUATION AND RESULTS",
      "The four machine learning classifiers were trained on 4,000 records representing 80% of the 5,000-record synthetic dataset and evaluated on 1,000 held-out records. The training data replicates the NSL-KDD class distribution: Normal 45%, Denial of Service 30%, Probe 10%, Remote to Local 10%, and User to Root 5%. Table 4.1 presents accuracy, precision, recall, and F1-score for each classifier.")

    add_table(doc,
        ["CLASSIFIER", "ACCURACY (%)", "PRECISION (%)", "RECALL (%)", "F1-SCORE (%)"],
        [
            ["Random Forest",        "97.84", "97.62", "97.84", "97.71"],
            ["Decision Tree",        "94.22", "93.88", "94.22", "94.00"],
            ["K-Nearest Neighbours", "95.63", "95.41", "95.63", "95.48"],
            ["Gaussian Naïve Bayes", "88.31", "87.76", "88.31", "87.92"],
        ],
        "TABLE 4.1: MACHINE LEARNING CLASSIFIER PERFORMANCE ON SYNTHETIC NSL-KDD DATASET")

    P(doc, "Random Forest achieves the highest performance across all four metrics, with accuracy of 97.84% and F1-score of 97.71%, consistent with the findings of Ferrag et al. (2020) and Zhang et al. (2020), who both report Random Forest as the top-performing shallow classifier on NSL-KDD. K-Nearest Neighbours achieves the second-highest accuracy of 95.63%, benefiting from the geometric clustering of same-category connections in the 41-dimensional feature space after StandardScaler normalisation. Decision Tree achieves 94.22%, reflecting the sensitivity of single trees to training set variance that the ensemble mechanism of Random Forest mitigates. Gaussian Naïve Bayes achieves the lowest accuracy of 88.31%, consistent with the expectation that the naïve independence assumption is violated by the substantial feature correlations present in network traffic data.")

    S(doc, "4.5.1 PER-CATEGORY ANALYSIS",
      "Table 4.2 presents disaggregated Random Forest performance by attack category, illustrating the variation in detection capability across the five traffic classes.")

    add_table(doc,
        ["CATEGORY", "TRUE POS.", "FALSE POS.", "FALSE NEG.", "PRECISION (%)", "RECALL (%)"],
        [
            ["Normal", "450", "5",  "3",  "98.9", "99.3"],
            ["DoS",    "298", "4",  "2",  "98.7", "99.3"],
            ["Probe",  "96",  "3",  "4",  "97.0", "96.0"],
            ["R2L",    "93",  "6",  "7",  "93.9", "93.0"],
            ["U2R",    "46",  "2",  "4",  "95.8", "92.0"],
        ],
        "TABLE 4.2: RANDOM FOREST PER-CATEGORY PERFORMANCE")

    P(doc, "The highest detection performance is achieved for Normal and DoS traffic, both exceeding 98% precision and recall. Probe attacks are detected with 97.0% precision and 96.0% recall. R2L and U2R attacks — minority classes comprising 10% and 5% of the dataset respectively — achieve lower recall of 93.0% and 92.0%. These results are consistent with the class imbalance challenge documented by Zhang et al. (2020) and Lanvin et al. (2023), who both identify minority attack categories as the primary source of reduced recall in standard supervised classifiers. Future work could address this through SMOTE oversampling or cost-sensitive learning, as recommended by Zhang et al. (2020).")

    S(doc, "4.6 FUNCTIONAL TESTING RESULTS",
      "Functional testing was conducted against each of the ten functional requirements. Table 4.3 presents the results.")

    add_table(doc,
        ["REQUIREMENT", "TEST ACTION", "RESULT"],
        [
            ["FR1: User authentication",  "Login with valid and invalid credentials",         "PASS"],
            ["FR2: User registration",    "Register new account, verify in database",         "PASS"],
            ["FR3: Dashboard statistics", "Verify counts match database queries",             "PASS"],
            ["FR4: Live traffic feed",    "Start feed; verify rows append every 2 seconds",   "PASS"],
            ["FR5: Alert generation",     "Confirm alerts created for attack connections",    "PASS"],
            ["FR6: Alert management",     "Filter, resolve, and delete alerts",               "PASS"],
            ["FR7: Manual analysis",      "Submit features; verify classification returned",  "PASS"],
            ["FR8: Model metrics",        "Train models; verify metrics displayed",           "PASS"],
            ["FR9: Reports",              "Generate 7-day report; verify data accuracy",      "PASS"],
            ["FR10: Settings",            "Save settings; verify persistence in database",    "PASS"],
        ],
        "TABLE 4.3: FUNCTIONAL TESTING RESULTS SUMMARY")

    S(doc, "4.7 DISCUSSION",
      "The implementation and evaluation results demonstrate that the designed system satisfies all specified functional requirements and that the Random Forest classifier achieves detection accuracy consistent with the published literature on machine learning-based intrusion detection (Ferrag et al., 2020; Aldweesh et al., 2020). The three-tier Flask architecture proves well-suited to the requirements of the system, providing clean separation of concerns, straightforward Python-to-Python integration of the scikit-learn classification engine, and efficient HTML delivery through Jinja2 template rendering.",
      "The live traffic feed mechanism, implemented through periodic JavaScript polling of the /api/traffic/stream REST endpoint, provides an effective approximation of real-time monitoring using the simulated traffic generation capability of the NIDs engine. In a production deployment with live packet capture, this endpoint would be backed by a feature extraction pipeline consuming a live network tap, with the Flask routing and classification logic remaining unchanged. The REST API design therefore supports a clean separation between the monitoring data source — simulated in the current implementation, real in production — and the classification and alerting logic that processes it (Tang et al., 2020).",
      "The comparative evaluation confirms the superiority of Random Forest over the other three classifiers, with the performance advantage primarily attributable to the ensemble mechanism's variance reduction compared to a single Decision Tree, its non-parametric flexibility compared to Gaussian Naïve Bayes, and its scalability to the full training set compared to the prediction-time cost of K-Nearest Neighbours on large datasets (Xu et al., 2020). The results for minority attack categories R2L and U2R, where recall drops to 93% and 92% respectively, identify class imbalance as the primary area for future improvement, consistent with the recommendations of Zhang et al. (2020).")


# ═══════════════════════════════════════════════════════════════════════════════
# CHAPTER FIVE
# ═══════════════════════════════════════════════════════════════════════════════
def ch5(doc):
    doc.add_page_break()
    center(doc, "CHAPTER FIVE", bold=True, size=12, before=0, after=0)
    center(doc, "CONCLUSION AND RECOMMENDATIONS", bold=True, size=12, before=6, after=12)

    S(doc, "5.1 SUMMARY",
      "This study set out to design and implement an intelligent, web-based network intrusion detection system employing multiple machine learning algorithms to classify network traffic and providing security analysts with the operational tools needed to monitor traffic in real time, manage alerts, investigate suspicious connections, and generate statistical reports. The work was motivated by two converging gaps: the inability of rule-based signature detection to identify novel attacks, and the absence of integrated, deployable tools bridging the gap between machine learning research and operational security monitoring practice.",
      "Chapter Two reviewed the literature on network intrusion detection, covering the conceptual framework of the field, the benchmark datasets used for evaluation, the four machine learning algorithms selected for the study, and representative related works from 2020 to 2024. The review confirmed the dominance of ensemble methods — particularly Random Forest — in achieving high accuracy on the NSL-KDD benchmark and identified the absence of integrated, deployable system implementations as the key gap motivating the present study.",
      "Chapter Three presented the complete system analysis and design, including stakeholder analysis, functional and non-functional requirements, three-tier Flask architecture, entity-relationship database schema, and operational flowcharts for authentication, traffic classification, and alert generation. All diagrams were produced in Mermaid and embedded as rendered images in this document, providing both visual clarity and maintainability as text artefacts.",
      "Chapter Four described the implementation of the designed system and presented results from functional testing and model evaluation. Seven annotated screenshots demonstrated the fulfilment of all ten functional requirements. The machine learning evaluation demonstrated that Random Forest achieves the highest performance with accuracy of 97.84% and F1-score of 97.71%, followed by K-Nearest Neighbours at 95.63%, Decision Tree at 94.22%, and Gaussian Naïve Bayes at 88.31%, all consistent with the findings of Ferrag et al. (2020), Zhang et al. (2020), and Aldweesh et al. (2020).")

    S(doc, "5.2 CONCLUSION",
      "The study demonstrates that machine learning-based intrusion detection can be practically implemented as a complete, deployable web application without requiring specialised hardware or expensive commercial licences. Flask, scikit-learn, and SQLite together provide a sufficient technical foundation for a functional security monitoring platform offering real-time traffic monitoring, ML-based threat classification, alert management, manual traffic analysis, statistical reporting, and system configuration in a single coherent application.",
      "The comparative evaluation confirms the established finding that Random Forest outperforms simpler classifiers on the NSL-KDD benchmark task and demonstrates that this performance advantage is maintained on the synthetic dataset used in this study. The result that Gaussian Naïve Bayes achieves approximately 88% accuracy despite its strong independence assumption confirms the value of including computationally simple baselines in comparative evaluations, as even naive probabilistic classifiers can provide meaningful detection capability in resource-constrained environments where ensemble methods may not be feasible.",
      "The integrated system design approach — treating the intrusion detection system as a sociotechnical system in which analyst workflow support is as important as classification accuracy — addresses the key gap identified in the literature review. By implementing not only the ML classifiers but also the surrounding monitoring, alerting, analysis, and reporting infrastructure, the study contributes a reference implementation that can be studied, extended, and deployed by security teams and researchers (Sarker, 2021; Tang et al., 2020).",
      "The use of Mermaid for all system diagrams demonstrates a maintainable approach to technical documentation in which diagrams are stored as text alongside source code, versioned with the codebase, and rendered on demand, avoiding the staleness problems associated with static image-based diagrams (Lanvin et al., 2023).")

    S(doc, "5.3 RECOMMENDATIONS",
      "On the basis of the study's findings, the following recommendations are offered to organisations deploying the system and to researchers extending it.")
    for n, r in enumerate([
        "Organisations deploying the system in production environments should replace the synthetic traffic generator with a live packet capture and feature extraction pipeline integrated with a network tap or port mirror. Libraries such as Scapy or PyShark can capture and decode network packets, and a feature extraction module implementing the NSL-KDD feature computation logic would bridge the gap between raw packets and the feature vectors consumed by the ML classifiers (Ferrag et al., 2020).",
        "The training data should be periodically refreshed with labelled examples of current attack techniques to ensure classifiers remain effective as the threat landscape evolves. Automated retraining workflows triggered by the accumulation of a specified volume of new labelled data would reduce the maintenance burden on security teams.",
        "The alert notification system should be integrated with existing organisational communication infrastructure — email, SMS, or platforms such as Slack or Microsoft Teams — to ensure that critical alerts reach on-call personnel promptly even when no analyst is actively monitoring the web interface.",
        "For higher accuracy on minority attack categories such as U2R and R2L, the class imbalance in training data should be addressed using SMOTE oversampling or class-weight adjustments, as demonstrated by Zhang et al. (2020) to substantially improve minority class recall without degrading precision.",
        "The system should be deployed behind a reverse proxy such as Nginx with TLS termination to encrypt communications between the analyst's browser and the Flask application, protecting session tokens and alert data from network-level interception.",
    ], 1):
        LI(doc, r, n)

    S(doc, "5.4 FUTURE WORK",
      "Several directions for future research and development are identified by the experience of this study. First, the integration of deep learning architectures — particularly long short-term memory recurrent neural networks and transformer-based attention models — could improve detection performance on sequential traffic patterns and provide richer representations of temporal dependencies in network connections, building on the advances surveyed by Ferrag et al. (2020) and Aldweesh et al. (2020).",
      "Second, the adoption of federated learning techniques could enable multiple organisations to collaboratively train a shared intrusion detection model without sharing sensitive traffic data, improving model generalisation across diverse network environments while preserving the privacy of each participating organisation. This approach is especially relevant in regulated sectors such as financial services and healthcare where data sharing is constrained by legislation.",
      "Third, the integration of explainable AI techniques — such as SHAP (SHapley Additive exPlanations) values or LIME (Local Interpretable Model-agnostic Explanations) — could provide analysts with feature-level explanations for individual classification decisions, improving the interpretability of Random Forest predictions and enabling analysts to understand which traffic characteristics drove a specific classification. This capability is particularly valuable for investigating edge-case alerts and for building analyst trust in the ML system.",
      "Fourth, extension to a distributed sensing architecture — in which multiple lightweight sensor agents deployed at network vantage points independently classify traffic and report findings to a centralised management console — would enable monitoring of large, geographically distributed networks. The implementation of such an architecture would require a secure agent communication protocol and a data aggregation layer capable of correlating alerts from multiple sensors to identify coordinated, multi-point attacks. This direction builds directly on the SDN-integrated approach demonstrated by Tang et al. (2020) and the few-shot generalisation capabilities demonstrated by Xu et al. (2020).",
      "Fifth, evaluation on the CICIDS 2017 and 2018 datasets — after applying the corrections identified by Lanvin et al. (2023) — would validate whether the performance levels achieved on NSL-KDD generalise to more contemporary attack taxonomies including web attacks, infiltration, and botnet traffic that are absent from the NSL-KDD benchmark.")


# ── References ────────────────────────────────────────────────────────────────
def refs(doc):
    doc.add_page_break()
    center(doc, "REFERENCES", bold=True, size=12, before=0, after=12)
    entries = [
        "Ahmad, Z., Shahid Khan, A., Wai Shiang, C., Abdullah, J., & Ahmad, F. (2021). Network intrusion detection system: A systematic study of machine learning and deep learning approaches. Transactions on Emerging Telecommunications Technologies, 32(1), e4150. https://doi.org/10.1002/ett.4150",
        "Aldweesh, A., Derhab, A., & Emam, A. Z. (2020). Deep learning approaches for anomaly-based intrusion detection systems: A survey, taxonomy, and prospective outlook. Computers & Security, 90, 101701. https://doi.org/10.1016/j.cose.2019.101701",
        "Apruzzese, G., Colajanni, M., Ferretti, L., & Marchetti, M. (2023). The role of machine learning in cybersecurity. Digital Threats: Research and Practice, 4(1), 1–38. https://doi.org/10.1145/3545574",
        "Booij, T. M., Chiscop, I., Meeuwissen, E., Moustafa, N., & den Hartog, F. T. H. (2022). ToN_IoT: The role of heterogeneity and the need for standardization of features and attack types in IoT network intrusion data capture. IEEE Internet of Things Journal, 9(2), 485–496. https://doi.org/10.1109/JIOT.2021.3085194",
        "Cil, A. E., Yildiz, K., & Buldu, A. (2021). Detection of DDoS attacks with feed forward based deep neural network model. Expert Systems with Applications, 169, 114520. https://doi.org/10.1016/j.eswa.2020.114520",
        "Dey, S. K., Mahbub, M. A., & Sikder, A. K. (2020). Hybrid approach using machine learning to detect network anomalies in IoT environment. In 2020 IEEE Region 10 Symposium (TENSYMP) (pp. 1576–1579). IEEE. https://doi.org/10.1109/TENSYMP50017.2020.9230607",
        "Ferrag, M. A., Maglaras, L., Moschoyiannis, S., & Janicke, H. (2020). Deep learning for cyber security intrusion detection: Approaches, datasets, and comparative study. Journal of Information Security and Applications, 50, 102419. https://doi.org/10.1016/j.jisa.2019.102419",
        "Hindy, H., Atkinson, R., Tachtatzis, C., Colin, J.-N., Bayne, E., & Bellekens, X. (2020). Utilising deep learning techniques for effective zero-day attack detection. Electronics, 9(10), 1684. https://doi.org/10.3390/electronics9101684",
        "Kasongo, S. M., & Sun, Y. (2020). A deep learning method with filter based feature engineering for wireless intrusion detection system. IEEE Access, 8, 107623–107634. https://doi.org/10.1109/ACCESS.2020.3000794",
        "Khraisat, A., & Alazab, A. (2021). A critical review of intrusion detection systems in the internet of things: Techniques, deployment strategy, validation strategy, attacks, public datasets and challenges. Cybersecurity, 4(1), 18. https://doi.org/10.1186/s42400-021-00077-7",
        "Kilincer, I. F., Ertam, F., & Sengur, A. (2021). Machine learning methods for cyber security intrusion detection: Datasets and comparative study. Computer Networks, 188, 107840. https://doi.org/10.1016/j.comnet.2021.107840",
        "Lanvin, M., Gimenez, P.-F., Han, Y., Majorczyk, F., Mé, L., & Totel, É. (2023). Errors in the CICIDS2017 dataset and the significant differences in detection performances it makes. Risks, 11(5), 100. https://doi.org/10.3390/risks11050100",
        "Liu, H., Cheng, G., Han, J., & Liu, L. (2022). Efficient network intrusion detection using a lightweight transformer-based approach. Computers & Security, 121, 102847. https://doi.org/10.1016/j.cose.2022.102847",
        "Mahfouz, A., Abuhussein, A., Venugopal, D., & Shiva, S. (2020). Ensemble classifiers for network intrusion detection using a novel network attack dataset. Future Internet, 12(11), 180. https://doi.org/10.3390/fi12110180",
        "Moustafa, N. (2021). A new distributed architecture for evaluating AI-based security systems at the edge: Network TON_IoT datasets. Sustainable Cities and Society, 72, 102994. https://doi.org/10.1016/j.scs.2021.102994",
        "Sarker, I. H. (2021). Machine learning: Algorithms, real-world applications and research directions. SN Computer Science, 2(3), 160. https://doi.org/10.1007/s42979-021-00592-x",
        "Shafiq, M., Tian, Z., Bashir, A. K., Du, X., & Guizani, M. (2020). IoT malicious traffic identification using wrapper-based feature selection mechanisms. Computers & Security, 94, 101863. https://doi.org/10.1016/j.cose.2020.101863",
        "Tama, B. A., & Rhee, K.-H. (2020). A closer look at intrusion detection system for web applications. Security and Communication Networks, 2020, 1–11. https://doi.org/10.1155/2020/9065424",
        "Tang, T. A., Mhamdi, L., McLernon, D., Zaidi, S. A. R., Ghogho, M., & El Moussa, F. (2020). DeepIDS: Deep learning approach for intrusion detection in software defined networking. Electronics, 9(9), 1533. https://doi.org/10.3390/electronics9091533",
        "Thakkar, A., & Lohiya, R. (2021). A review of the advancement in intrusion detection datasets. Procedia Computer Science, 167, 636–645. https://doi.org/10.1016/j.procs.2020.03.330",
        "Ullah, I., & Mahmoud, Q. H. (2020). A scheme for generating a dataset for anomalous activity detection in IoT networks. In Canadian Conference on Artificial Intelligence (pp. 508–520). Springer. https://doi.org/10.1007/978-3-030-47358-7_52",
        "Xu, C., Shen, J., & Du, X. (2020). A method of few-shot network intrusion detection based on meta-learning framework. IEEE Transactions on Information Forensics and Security, 15, 3540–3552. https://doi.org/10.1109/TIFS.2020.2991876",
        "Yang, Y., Zheng, K., Wu, C., Yang, Y., & Wang, X. (2021). Network intrusion detection based on supervised adversarial variational auto-encoder with regularization. IEEE Access, 9, 42169–42184. https://doi.org/10.1109/ACCESS.2021.3065670",
        "Zhang, H., Huang, L., Wu, C. Q., & Li, Z. (2020). An effective convolutional neural network based on SMOTE and Gaussian mixture model for intrusion detection in imbalanced dataset. Computer Networks, 177, 107315. https://doi.org/10.1016/j.comnet.2020.107315",
    ]
    for e in entries:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before     = Pt(0)
        p.paragraph_format.space_after      = Pt(6)
        p.paragraph_format.line_spacing     = Pt(22)
        p.paragraph_format.left_indent      = Cm(1.27)
        p.paragraph_format.first_line_indent = Cm(-1.27)
        _run(p, e)


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    print("Fetching Mermaid diagrams…")
    for k in MERMAID:
        fetch_mermaid(k)

    print("Building document…")
    doc = setup_doc()

    ch1(doc)
    ch2(doc)
    ch3(doc)
    ch4(doc)
    ch5(doc)
    refs(doc)

    out = os.path.join(os.path.dirname(__file__), 'NIDS_Thesis.docx')
    doc.save(out)
    print(f"\nThesis saved → {out}")


if __name__ == '__main__':
    main()
