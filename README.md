# 🗳️ VoteX — Secure Campus Election System

VoteX is a security-focused web-based election platform designed to demonstrate how modern cryptographic techniques can be applied to ensure **confidentiality, integrity, and voter anonymity** in digital voting systems.

---

## 🚀 Live Demo

👉 [Try it here](https://abu19.pythonanywhere.com)

---

## 🎯 Project Objective

The goal of this project is to design and implement a **secure, transparent, and tamper-resistant voting system** that eliminates common vulnerabilities in traditional e-voting systems.

---

## 🔐 Core Security Features

### 1. Voter Authentication

* Email-based OTP verification
* Secure password hashing
* Session management using Flask-Login

### 2. Vote Confidentiality

* Hybrid encryption:

  * AES (for vote encryption)
  * RSA (for secure key exchange)
* Votes stored as encrypted data

### 3. Voter Anonymity

* No direct link between voter identity and stored vote
* Token-based voting system
* One-time voting enforcement

### 4. Data Integrity (Blockchain Concept)

* Each vote includes:

  * `vote_hash`
  * `prev_hash`
* Forms a chain structure to detect tampering

### 5. Vote Verification

* Users can verify their vote without revealing identity
* Ensures transparency and trust

---

## 🧠 System Architecture

User → Authentication → Token → Vote Encryption → Database Storage → Hash Chain → Verification

---

## 🛠️ Tech Stack

 Layer    | Technology               
 -------- | ------------------------ 
 Backend  | Flask (Python)           
 Database | SQLite                   
 ORM      | SQLAlchemy               
 Security | Cryptography (RSA + AES) 
 Frontend | HTML, CSS, JavaScript    

---

## 📂 Project Structure

```
app.py           # App entry point
models.py        # Database models
auth.py          # Authentication logic
vote.py          # Voting system
admin.py         # Admin dashboard
verify.py        # Vote verification
crypto_utils.py  # Encryption logic
templates/       # HTML pages
static/          # CSS, images
```

---

## 🔍 Key Highlights

✔ Secure voting using cryptographic principles
✔ Blockchain-inspired vote integrity
✔ Fully functional admin panel
✔ Real-time vote tallying
✔ Clean and modern UI

---



## Author

 Tesfaye Birhanu
