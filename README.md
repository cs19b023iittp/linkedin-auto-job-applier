# LinkedIn Auto Job Applier

**Kuthadi Pradeep Das**

Automates LinkedIn Easy Apply using your local config files (Python + Selenium). UK job search setup included.

| | |
|---|---|
| **GitHub** | https://github.com/cs19b023iittp |
| **LinkedIn** | https://www.linkedin.com/in/pradeepdaskuthadi/ |
| **Repository** | https://github.com/cs19b023iittp/linkedin-auto-job-applier |

Edit name and links at the top of **`config/settings.py`**.

---

## Quick start

1. Python 3.10+ and Google Chrome installed.
2. Install packages:
   ```bash
   pip install undetected-chromedriver pyautogui setuptools openai flask-cors flask
   ```
3. Copy example config files:
   ```bash
   copy config\secrets.py.example config\secrets.py
   copy config\personals.py.example config\personals.py
   ```
4. Edit `config/secrets.py`, `config/personals.py`, `config/questions.py`, `config/search.py`, `config/settings.py`
5. Run:
   ```bash
   python runAiBot.py
   ```

Windows: optional `setup/windows-setup.bat`

---

## Disclaimer

Not affiliated with LinkedIn. Use at your own risk. Comply with LinkedIn’s terms and applicable laws.

**Kuthadi Pradeep Das** is not liable for account restrictions or misuse.
