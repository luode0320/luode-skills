import re


BUSINESS_DIRS = ["service", "controller", "router", "migrate", "migration"]


VERSION_SUFFIX_RE = re.compile(r"^(?P<base>.+)_v(?P<num>[0-9]+)$")
