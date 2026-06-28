# This file imports the parsers and place it inside a variable
# Regular modules
import json
# We import the parsers into this file.
from . import sshd_v10_3p1

PARSER_COLLECTION = {
    "sshd_v10_3p1": sshd_v10_3p1.parse
}

def get_parser(service_name):
    return PARSER_COLLECTION.get(service_name)
