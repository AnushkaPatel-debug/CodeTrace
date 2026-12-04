from app.services.ast_parser import ASTParser
import json

source_code = """
import os
import requests as req
from fastapi import FastAPI

def payment():
    return True

def checkout():
    payment()

def place_order():
    checkout()

class Order:
    def process(self):
        place_order()
"""

parser = ASTParser(source_code)

result = parser.analyze()

print(json.dumps(result, indent=4))