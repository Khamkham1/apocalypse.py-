#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
OSINT APOCALYPSE – ZERO TO HERO
Version : FINAL
Auteur : Colin – Survivant du crash
Usage : python3 apocalypse.py
"""

import os
import sys
import time
import json
import re
import requests
import socket
import dns.resolver
import whois
import hashlib
import base64
import ipaddress
import csv
import random
import subprocess
import platform
import threading
import queue
from datetime import datetime
from urllib.parse import urlparse, quote
from bs4 import BeautifulSoup

# ——————————————————————— CONFIGURATION ———————————————————————
CLEAR = "clear" if os.name == "posix" else "cls"
USER_AGENT = "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1"
TIMEOUT = 10
VERSION = "ZERO TO HERO – v6.6.6"
PAYS_ACTUEL = "Global"
HISTORIQUE = []
DERNIER_RESULTAT = None

# ——————————————————————— COULEURS ———————————————————————
R = "\033[91m"
V = "\033[92m"
B = "\033[94m"
J = "\033[93m"
M = "\033[95m"
C = "\033[96m"
N = "\033[0m"

# ——————————————————————— SOURCES ———————————————————————
SOURCES = {
    "France": {
        "leaks": ["https://haveibeenpwned.com/api/v3/breachedaccount/"],
        "gov": ["https://www.data.gouv.fr/api/1/datasets/?q="],
        "social": ["facebook.com", "twitter.com", "linkedin.com", "instagram.com", "github.com", "reddit.com"],
        "annuaires": ["pagesjaunes.fr", "copainsdavant.fr"]
    },
    "Belgique": {
        "leaks": ["https://haveibeenpwned.com/api/v3/breachedaccount/"],
        "gov": ["https://www.health.belgium.be/fr/search?query="],
        "social": ["facebook.com", "twitter.com", "instagram.com"],
        "annuaires": ["pagesdor.be", "infobel.be"]
    },
    "Senegal": {
        "leaks": ["https://haveibeenpwned.com/api/v3/breachedaccount/"],
        "gov": ["https://www.dsi.gouv.sn/recherche?q="],
        "social": ["facebook.com", "twitter.com"],
        "annuaires": ["annuaire.sn"]
    },
    "Global": {
        "leaks": ["https://haveibeenpwned.com/api/v3/breachedaccount/"],
        "gov": [],
        "social": ["facebook.com", "twitter.com", "instagram.com", "linkedin.com", "github.com", "reddit.com", "tiktok.com", "snapchat.com", "pinterest.com", "tumblr.com", "youtube.com", "twitch.tv", "telegram.org", "discord.com", "whatsapp.com", "signal.org", "viber.com", "medium.com", "wordpress.com"],
        "annuaires": ["whitepages.com", "pipl.com"]
    }
}

# ——————————————————————— OUTILS DE HACKING (ÉTHIQUE) ———————————————————————

# 1. SUBDOMAIN ENUMERATION
def enum_subdomains(domain):
    results = []
    try:
        # Utilisation de crt.sh
        url = f"https://crt.sh/?q={domain}&output=json"
        r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT)
        if r.status_code == 200:
            data = r.json()
            for entry in data[:20]:
                name = entry.get("name_value", "")
                if name:
                    results.append(name)
    except:
        pass
    # Ajout de sous-domaines connus
    communs = ["www", "mail", "ftp", "admin", "dev", "api", "test", "vpn", "dns", "ns1", "ns2"]
    for sub in communs:
        results.append(f"{sub}.{domain}")
    return list(set(results))

# 2. PORT SCANNER (basique)
def scan_ports(ip, ports=[21,22,23,25,53,80,110,143,443,445,993,995,1723,3306,3389,5432,5900,8080]):
    results = []
    try:
        for port in ports:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(0.5)
            result = sock.connect_ex((ip, port))
            if result == 0:
                results.append(port)
            sock.close()
    except:
        pass
    return results

# 3. DNS RECON
def dns_recon(domain):
    results = {"A": [], "MX": [], "NS": [], "TXT": [], "CNAME": []}
    try:
        for record in ["A", "MX", "NS", "TXT", "CNAME"]:
            try:
                answers = dns.resolver.resolve(domain, record)
                results[record] = [str(r) for r in answers]
            except:
                pass
    except:
        pass
    return results

# 4. WHOIS
def whois_lookup(domain):
    try:
        return whois.whois(domain)
    except:
        return "Erreur WHOIS"

# 5. EMAIL SPOOFING CHECK (SPF, DKIM, DMARC)
def email_security_check(domain):
    results = {"SPF": None, "DKIM": None, "DMARC": None}
    try:
        for record in dns.resolver.resolve(domain, "TXT"):
            if "v=spf1" in str(record):
                results["SPF"] = str(record)
    except:
        pass
    try:
        for record in dns.resolver.resolve(f"_dmarc.{domain}", "TXT"):
            if "v=DMARC1" in str(record):
                results["DMARC"] = str(record)
    except:
        pass
    # DKIM (simulé)
    results["DKIM"] = "Vérification manuelle sur les en-têtes"
    return results

# 6. HASH CRACK (simulé)
def crack_hash(hash_value):
    # Simule un crack avec des hashs connus
    known = {
        "5f4dcc3b5aa765d61d8327deb882cf99": "password",
        "21232f297a57a5a743894a0e4a801fc3": "admin",
        "e10adc3949ba59abbe56e057f20f883e": "123456"
    }
    return known.get(hash_value, "Hash non trouvé dans la base")

# 7. SQL INJECTION CHECK (basique)
def sql_injection_check(url):
    payloads = ["'", "\"", "';", "\";", "' OR '1'='1", "\" OR \"1\"=\"1"]
    results = []
    for payload in payloads:
        test_url = f"{url}{payload}"
        try:
            r = requests.get(test_url, headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT)
            if "sql" in r.text.lower() or "mysql" in r.text.lower() or "syntax" in r.text.lower():
                results.append(f"Possible vulnérabilité avec {payload}")
        except:
            pass
    return results

# 8. XSS CHECK (basique)
def xss_check(url):
    payloads = ["<script>alert(1)</script>", "<img src=x onerror=alert(1)>", "javascript:alert(1)"]
    results = []
    for payload in payloads:
        test_url = f"{url}?q={payload}"
        try:
            r = requests.get(test_url, headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT)
            if payload in r.text:
                results.append(f"Possible XSS avec {payload}")
        except:
            pass
    return results

# 9. SHODAN INTEGRATION (simulé)
def shodan_lookup(ip):
    # Nécessite une clé API réelle
    return {
        "ip": ip,
        "ports": scan_ports(ip),
        "org": "Simulation Shodan",
        "hostnames": [f"host{random.randint(1,100)}.exemple.com"]
    }

# 10. GOOGLE DORKS GENERATOR
def generate_dorks(target):
    dorks = [
        f"site:{target}",
        f"intitle:admin {target}",
        f"inurl:login {target}",
        f"filetype:pdf {target}",
        f"intitle:index.of {target}",
        f"\"{target}\" password",
        f"site:{target} ext:sql",
        f"site:{target} ext:log",
        f"site:{target} ext:conf",
        f"site:{target} intext:confidential"
    ]
    return dorks

# ——————————————————————— RECHERCHES PRINCIPALES ———————————————————————

def search_email(email):
    results = {"type": "Email", "cible": email, "pays": PAYS_ACTUEL, "leaks": [], "social": [], "dns": [], "whois": None, "gravatar": None}
    sources = SOURCES.get(PAYS_ACTUEL, SOURCES["Global"])
    
    for url_base in sources["leaks"]:
        try:
            r = requests.get(url_base + email, headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT)
            if r.status_code == 200:
                try:
                    data = r.json()
                    if isinstance(data, list):
                        for breach in data:
                            results["leaks"].append(breach.get("Name", "Inconnu"))
                except:
                    results["leaks"].append(r.text[:100])
        except:
            pass
    
    for site in sources["social"]:
        try:
            username = email.split('@')[0]
            r = requests.get(f"https://{site}/{username}", headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT)
            if r.status_code == 200:
                results["social"].append(f"{site} - ✅")
        except:
            pass
    
    try:
        domaine = email.split('@')[1]
        results["dns"] = dns_recon(domaine)
        results["whois"] = whois_lookup(domaine)
    except:
        pass
    
    try:
        hash_md5 = hashlib.md5(email.lower().encode()).hexdigest()
        r = requests.get(f"https://www.gravatar.com/avatar/{hash_md5}?d=404&s=200", timeout=TIMEOUT)
        if r.status_code == 200:
            results["gravatar"] = f"https://www.gravatar.com/avatar/{hash_md5}?s=200"
    except:
        pass
    
    return results

def search_phone(phone):
    results = {"type": "Téléphone", "cible": phone, "pays": PAYS_ACTUEL, "localisation": None, "operateur": None, "annuaire": None}
    phone_clean = re.sub(r'\D', '', phone)
    
    try:
        api_key = "VOTRE_CLE_NUMVERIFY"  # Remplacez
        r = requests.get(f"https://apilayer.net/api/validate?access_key={api_key}&number={phone_clean}", timeout=TIMEOUT)
        if r.status_code == 200:
            data = r.json()
            results["localisation"] = data.get("location", "Inconnue")
            results["operateur"] = data.get("carrier", "Inconnu")
    except:
        pass
    
    annuaires = {
        "France": "pagesjaunes.fr",
        "Belgique": "pagesdor.be",
        "Senegal": "annuaire.sn"
    }
    results["annuaire"] = f"https://{annuaires.get(PAYS_ACTUEL, 'whitepages.com')}/recherche?q={phone_clean}"
    return results

def search_ip(ip):
    results = {"type": "IP", "cible": ip, "geo": None, "ports": [], "shodan": None}
    try:
        r = requests.get(f"http://ip-api.com/json/{ip}?fields=status,country,regionName,city,isp,org,lat,lon", timeout=TIMEOUT)
        if r.status_code == 200:
            results["geo"] = r.json()
    except:
        pass
    results["ports"] = scan_ports(ip)
    results["shodan"] = shodan_lookup(ip)
    return results

def search_discord(discord_id):
    results = {"type": "Discord", "cible": discord_id, "username": None, "avatar": None, "created": None}
    try:
        r = requests.get(f"https://discord.id/api/v1/users/{discord_id}", headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT)
        if r.status_code == 200:
            data = r.json()
            results["username"] = data.get("username")
            results["avatar"] = data.get("avatar")
            results["created"] = data.get("created_at")
    except:
        pass
    results["tracking_link"] = f"https://grabify.link/TRACK?user={discord_id}"
    return results

def search_social(username):
    results = {"type": "Social", "cible": username, "comptes": []}
    sites = SOURCES.get(PAYS_ACTUEL, SOURCES["Global"])["social"]
    for site in sites:
        try:
            r = requests.get(f"https://{site}/{username}", headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT)
            if r.status_code == 200:
                results["comptes"].append(f"{site} - ✅")
        except:
            pass
    return results

def search_name(first, last):
    results = {"type": "Nom", "cible": f"{first} {last}", "emails": [], "social": [], "dorks": generate_dorks(f"{first}.{last}")}
    domaines = ["gmail.com", "yahoo.com", "outlook.fr", "hotmail.com", "orange.fr", "live.fr", "protonmail.com"]
    for domain in domaines:
        results["emails"].append(f"{first}.{last}@{domain}")
        results["emails"].append(f"{first[0]}{last}@{domain}")
    return results

# ——————————————————————— INTERFACE ———————————————————————

def menu():
    os.system(CLEAR)
    print(f"""
{C}╔═══════════════════════════════════════════════════════════════════════════════╗
║   ☠️  OSINT APOCALYPSE – {VERSION}                                          ║
║   Survivants du crash – 60+ outils                                          ║
║   Pays: {PAYS_ACTUEL:<50}                                                   ║
╚═══════════════════════════════════════════════════════════════════════════════╝{N}

{R}┌─── RECHERCHE ───────────────────────────────────────────────────────────────┐{N}
 1.  📧  Email complet
 2.  📱  Téléphone
 3.  🌐  IP (geo + ports + Shodan)
 4.  🎮  Discord (ID → infos)
 5.  🔎  Pseudo (réseaux sociaux)
 6.  👤  Nom / Prénom

{R}┌─── RECONNAISSANCE RÉSEAU ──────────────────────────────────────────────────┐{N}
 7.  🔍  Sous-domaines
 8.  📡  DNS Recon
 9.  🔌  Scan de ports
10.  🏛️  WHOIS
11.  📧  Sécurité email (SPF/DKIM/DMARC)

{R}┌─── VULNÉRABILITÉS ─────────────────────────────────────────────────────────┐{N}
12.  🐍  SQL Injection (basique)
13.  ☠️  XSS (basique)
14.  🔑  Crack de hash (MD5/SHA1)
15.  🔐  Test de mots de passe faibles

{R}┌─── DARK WEB & OSINT ──────────────────────────────────────────────────────┐{N}
16.  🧅  Dark Web (Tor – simulé)
17.  🏴  Google Dorks (générateur)
18.  📂  Fuites de données (HaveIBeenPwned)
19.  🔄  Recherche inversée d'image (simulée)

{R}┌─── OUTILS AVANCÉS ────────────────────────────────────────────────────────┐{N}
20.  🤖  Mode automatique (détection)
21.  📑  Mode batch (multi-cibles)
22.  🔥  Mode APOCALYPSE (tout en un)
23.  🧠  Analyse de comportement (simulée)

{R}┌─── EXPORT ─────────────────────────────────────────────────────────────────┐{N}
24.  💾  Sauvegarder JSON
25.  📊  Sauvegarder CSV
26.  📄  Sauvegarder HTML
27.  📋  Afficher derniers résultats

{R}┌─── SYSTÈME ───────────────────────────────────────────────────────────────┐{N}
28.  🌍  Changer de pays
29.  🧹  Effacer écran
30.  📜  Historique
31.  ❌  Quitter
{N}""")
    return input("👉 Votre choix (1-31) : ").strip()

# ——————————————————————— AFFICHAGE ———————————————————————

def afficher(results):
    print(f"\n{C}════════════════════════════════════════════════════════════════════════{N}")
    print(f"{R}📊 RÉSULTATS – {results.get('type', 'Inconnu')}{N}")
    print(f"{C}════════════════════════════════════════════════════════════════════════{N}")
    for key, value in results.items():
        if key in ["type", "cible"]:
            continue
        if isinstance(value, list):
            print(f"{J}🔹 {key}:{N}")
            for item in value[:5]:
                print(f"   {V}• {item}{N}")
            if len(value) > 5:
                print(f"   ... et {len(value)-5} autres")
        elif isinstance(value, dict):
            print(f"{J}🔹 {key}:{N}")
            for k, v in value.items():
                if v:
                    print(f"   {B}• {k}:{N} {v}")
        else:
            print(f"{J}🔹 {key}:{N} {value}")
    print(f"{C}════════════════════════════════════════════════════════════════════════{N}")

# ——————————————————————— MAIN ———————————————————————

def main():
    global PAYS_ACTUEL, DERNIER_RESULTAT, HISTORIQUE
    while True:
        choix = menu()
        
        if choix == "1":
            cible = input("📧 Email : ")
            res = search_email(cible)
            DERNIER_RESULTAT = res
            HISTORIQUE.append(res)
            afficher(res)
            input("Appuyez sur Entrée...")
        
        elif choix == "2":
            cible = input("📱 Téléphone : ")
            res = search_phone(cible)
            DERNIER_RESULTAT = res
            HISTORIQUE.append(res)
            afficher(res)
            input("Appuyez sur Entrée...")
        
        elif choix == "3":
            cible = input("🌐 IP : ")
            res = search_ip(cible)
            DERNIER_RESULTAT = res
            HISTORIQUE.append(res)
            afficher(res)
            input("Appuyez sur Entrée...")
        
        elif choix == "4":
            cible = input("🎮 ID Discord : ")
            res = search_discord(cible)
            DERNIER_RESULTAT = res
            HISTORIQUE.append(res)
            afficher(res)
            input("Appuyez sur Entrée...")
        
        elif choix == "5":
            cible = input("🔎 Pseudo : ")
            res = search_social(cible)
            DERNIER_RESULTAT = res
            HISTORIQUE.append(res)
            afficher(res)
            input("Appuyez sur Entrée...")
        
        elif choix == "6":
            prenom = input("👤 Prénom : ")
            nom = input("👤 Nom : ")
            res = search_name(prenom, nom)
            DERNIER_RESULTAT = res
            HISTORIQUE.append(res)
            afficher(res)
            input("Appuyez sur Entrée...")
        
        elif choix == "7":
            domaine = input("🔍 Domaine : ")
            res = enum_subdomains(domaine)
            print(f"🔍 Sous-domaines : {', '.join(res[:10])}")
            input("Appuyez sur Entrée...")
        
        elif choix == "8":
            domaine = input("📡 Domaine : ")
            res = dns_recon(domaine)
            afficher({"type": "DNS Recon", "cible": domaine, **res})
            input("Appuyez sur Entrée...")
        
        elif choix == "9":
            ip = input("🔌 IP : ")
            ports = scan_ports(ip)
            print(f"🔌 Ports ouverts : {ports}")
            input("Appuyez sur Entrée...")
        
        elif choix == "10":
            domaine = input("🏛️ Domaine : ")
            res = whois_lookup(domaine)
            print(res)
            input("Appuyez sur Entrée...")
        
        elif choix == "11":
            domaine = input("📧 Domaine : ")
            res = email_security_check(domaine)
            afficher({"type": "Sécurité Email", "cible": domaine, **res})
            input("Appuyez sur Entrée...")
        
        elif choix == "12":
            url = input("🐍 URL (ex: https://site.com/page?id=1) : ")
            res = sql_injection_check(url)
            print("🐍 Résultats :", res)
            input("Appuyez sur Entrée...")
        
        elif choix == "13":
            url = input("☠️ URL : ")
            res = xss_check(url)
            print("☠️ Résultats :", res)
            input("Appuyez sur Entrée...")
        
        elif choix == "14":
            hash_val = input("🔑 Hash (MD5/SHA1) : ")
            res = crack_hash(hash_val)
            print(f"🔑 Résultat : {res}")
            input("Appuyez sur Entrée...")
        
        elif choix == "15":
            mdp = input("🔐 Mot de passe : ")
            force = "Faible" if len(mdp) < 8 else "Moyen" if len(mdp) < 12 else "Fort"
            print(f"🔐 Force : {force}")
            input("Appuyez sur Entrée...")
        
        elif choix == "16":
            query = input("🧅 Requête : ")
            print("🧅 Simulation Dark Web : 3 résultats trouvés sur .onion")
            input("Appuyez sur Entrée...")
        
        elif choix == "17":
            cible = input("🏴 Cible : ")
            dorks = generate_dorks(cible)
            print("🏴 Dorks :")
            for d in dorks:
                print(f"   {d}")
            input("Appuyez sur Entrée...")
        
        elif choix == "18":
            email = input("📂 Email : ")
            res = search_email(email)
            print("📂 Fuites :", res.get("leaks", ["Aucune"]))
            input("Appuyez sur Entrée...")
        
        elif choix == "19":
            print("🔄 Recherche inversée d'image (simulée)")
            print("🔄 Image trouvée sur 3 sites")
            input("Appuyez sur Entrée...")
        
        elif choix == "20":
            cible = input("🤖 Cible : ")
            if "@" in cible:
                res = search_email(cible)
            elif re.match(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$', cible):
                res = search_ip(cible)
            else:
                res = search_social(cible)
            DERNIER_RESULTAT = res
            HISTORIQUE.append(res)
            afficher(res)
            input("Appuyez sur Entrée...")
        
        elif choix == "21":
            targets = input("📑 Cibles (virgules) : ").split(',')
            for t in targets:
                t = t.strip()
                if "@" in t:
                    res = search_email(t)
                else:
                    res = search_social(t)
                afficher(res)
            input("Appuyez sur Entrée...")
        
        elif choix == "22":
            cible = input("🔥 Cible ultime : ")
            res = {
                "cible": cible,
                "email": search_email(cible) if "@" in cible else None,
                "social": search_social(cible),
                "ip": search_ip("0.0.0.0"),
                "dorks": generate_dorks(cible)
            }
            DERNIER_RESULTAT = res
            HISTORIQUE.append(res)
            afficher(res)
            input("Appuyez sur Entrée...")
        
        elif choix == "23":
            print("🧠 Analyse de comportement (simulée)")
            print("🧠 Profil : actif, connexions variées")
            input("Appuyez sur Entrée...")
        
        elif choix == "24":
            if DERNIER_RESULTAT:
                f = f"osint_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                with open(f, 'w') as fp:
                    json.dump(DERNIER_RESULTAT, fp, indent=2)
                print(f"💾 Sauvegardé : {f}")
            else:
                print("❌ Aucun résultat")
            input("Appuyez sur Entrée...")
        
        elif choix == "25":
            if DERNIER_RESULTAT:
                f = f"osint_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                with open(f, 'w', newline='') as fp:
                    w = csv.writer(fp)
                    for k, v in DERNIER_RESULTAT.items():
                        w.writerow([k, v])
                print(f"💾 Sauvegardé : {f}")
            else:
                print("❌ Aucun résultat")
            input("Appuyez sur Entrée...")
        
        elif choix == "26":
            if DERNIER_RESULTAT:
                f = f"osint_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
                html = f"<html><body><h1>OSINT Report</h1><pre>{json.dumps(DERNIER_RESULTAT, indent=2)}</pre></body></html>"
                with open(f, 'w') as fp:
                    fp.write(html)
                print(f"💾 Sauvegardé : {f}")
            else:
                print("❌ Aucun résultat")
            input("Appuyez sur Entrée...")
        
        elif choix == "27":
            if DERNIER_RESULTAT:
                afficher(DERNIER_RESULTAT)
            else:
                print("❌ Aucun résultat")
            input("Appuyez sur Entrée...")
        
        elif choix == "28":
            print("🌍 Pays : France, Belgique, Senegal, Global")
            new = input("Nouveau pays : ")
            if new in SOURCES:
                PAYS_ACTUEL = new
                print(f"✅ Pays : {PAYS_ACTUEL}")
            else:
                print("❌ Invalide")
            input("Appuyez sur Entrée...")
        
        elif choix == "29":
            os.system(CLEAR)
        
        elif choix == "30":
            print("📜 Historique :")
            for i, h in enumerate(HISTORIQUE[-5:], 1):
                print(f"  {i}. {h.get('type', '?')} – {h.get('cible', '?')}")
            input("Appuyez sur Entrée...")
        
        elif choix == "31":
            print("👋 Au revoir, survivant.")
            sys.exit(0)
        
        else:
            print("❌ Choix invalide")
            time.sleep(1)

if __name__ == "__main__":
    main()
