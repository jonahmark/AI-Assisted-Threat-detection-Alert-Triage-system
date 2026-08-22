"""
Configuration for NSL-KDD dataset preprocessing.
NSL-KDD has 41 features + 1 label + 1 difficulty score = 43 columns.
"""

# All 43 column names in NSL-KDD
NSL_KDD_COLUMNS = [
    "duration", "protocol_type", "service", "flag",
    "src_bytes", "dst_bytes", "land", "wrong_fragment", "urgent",
    "hot", "num_failed_logins", "logged_in", "num_compromised",
    "root_shell", "su_attempted", "num_root", "num_file_creations",
    "num_shells", "num_access_files", "num_outbound_cmds",
    "is_host_login", "is_guest_login", "count", "srv_count",
    "serror_rate", "srv_serror_rate", "rerror_rate", "srv_rerror_rate",
    "same_srv_rate", "diff_srv_rate", "srv_diff_host_rate",
    "dst_host_count", "dst_host_srv_count", "dst_host_same_srv_rate",
    "dst_host_diff_srv_rate", "dst_host_same_src_port_rate",
    "dst_host_srv_diff_host_rate", "dst_host_serror_rate",
    "dst_host_srv_serror_rate", "dst_host_rerror_rate",
    "dst_host_srv_rerror_rate",
    "label",         # attack type string e.g. "normal", "neptune", "smurf"
    "difficulty"     # difficulty score 0-21 (we drop this)
]

# Map raw NSL-KDD attack labels → 5 categories
ATTACK_CATEGORY_MAP = {
    # Normal
    "normal":    "Normal",

    # DoS — Denial of Service
    "back":      "DoS",
    "land":      "DoS",
    "neptune":   "DoS",
    "pod":       "DoS",
    "smurf":     "DoS",
    "teardrop":  "DoS",
    "apache2":   "DoS",
    "udpstorm":  "DoS",
    "processtable": "DoS",
    "mailbomb":  "DoS",

    # Probe — Surveillance / Scanning
    "ipsweep":   "Probe",
    "nmap":      "Probe",
    "portsweep": "Probe",
    "satan":     "Probe",
    "mscan":     "Probe",
    "saint":     "Probe",

    # R2L — Remote to Local (unauthorised access from remote)
    "ftp_write": "R2L",
    "guess_passwd": "R2L",
    "imap":      "R2L",
    "multihop":  "R2L",
    "phf":       "R2L",
    "spy":       "R2L",
    "warezclient": "R2L",
    "warezmaster": "R2L",
    "sendmail":  "R2L",
    "named":     "R2L",
    "snmpattack": "R2L",
    "snmpguess": "R2L",
    "xlock":     "R2L",
    "xsnoop":    "R2L",
    "worm":      "R2L",

    # U2R — User to Root (privilege escalation)
    "buffer_overflow": "U2R",
    "loadmodule": "U2R",
    "perl":       "U2R",
    "rootkit":    "U2R",
    "httptunnel": "U2R",
    "ps":         "U2R",
    "sqlattack":  "U2R",
    "xterm":      "U2R",
}

# Severity mapping: attack category → alert severity
SEVERITY_MAP = {
    "Normal": "None",
    "Probe":  "Low",
    "R2L":    "Medium",
    "DoS":    "High",
    "U2R":    "Critical",
}

# Severity colour for dashboard display
SEVERITY_COLOR = {
    "None":     "#64748B",
    "Low":      "#3B82F6",
    "Medium":   "#F59E0B",
    "High":     "#EF4444",
    "Critical": "#7C3AED",
}

# Categorical columns that need encoding
CATEGORICAL_COLS = ["protocol_type", "service", "flag"]

# Numeric columns (all others except label/difficulty)
NUMERIC_COLS = [c for c in NSL_KDD_COLUMNS
                if c not in CATEGORICAL_COLS + ["label", "difficulty"]]
