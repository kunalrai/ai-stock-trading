# 🔐 Security Guidelines - AI Stock Trading Dashboard

## ⚠️ CRITICAL: Protect Your API Keys

### **Never Commit These Files:**
- `.env` - Contains your API keys
- Any file with `secret`, `key`, or `credential` in the name
- Trading logs with account information
- Database files with user data

### **API Key Security Checklist:**

#### ✅ **DO:**
- Keep `.env` file in `.gitignore` (already configured)
- Use `.env.example` as a template for new setups
- Rotate API keys regularly (every 3-6 months)
- Use different API keys for development and production
- Set up proper file permissions (600) on sensitive files
- Use environment variables in production deployments

#### ❌ **DON'T:**
- Share API keys in chat, email, or documents
- Commit `.env` files to version control
- Use production API keys for testing
- Store API keys in code comments
- Share screenshots containing API keys
- Use default passwords or keys

### **Current API Providers:**

#### **Zerodha Kite API**
- **Risk Level**: HIGH (Full trading access)
- **Permissions**: Can place trades, access account data
- **Security**: Use 2FA, IP whitelisting if available
- **Rotation**: Every 3 months recommended

#### **Finnhub API** 
- **Risk Level**: LOW (Read-only market data)
- **Permissions**: Market data access only
- **Security**: Standard API key protection
- **Rotation**: Every 6 months

#### **Alpha Vantage API**
- **Risk Level**: LOW (Read-only market data)  
- **Permissions**: Market data access only
- **Security**: Standard API key protection
- **Rotation**: Every 6 months

### **Production Deployment Security:**

#### **Environment Variables:**
```bash
# Use system environment variables
export ZERODHA_KEY="your_key_here"
export ZERODHA_SECRET="your_secret_here"

# Or use a secrets management service
# AWS Secrets Manager, Azure Key Vault, etc.
```

#### **File Permissions:**
```bash
# Secure .env file permissions
chmod 600 .env

# Secure log files
chmod 640 *.log
```

#### **Web Server Security:**
- Use HTTPS in production
- Implement rate limiting
- Set up proper CORS policies  
- Use secure session management
- Implement IP whitelisting for admin functions

### **Incident Response:**

#### **If API Key is Compromised:**
1. **Immediately** revoke the compromised key
2. Generate new API credentials
3. Update `.env` file with new keys
4. Restart the application
5. Monitor account for unauthorized activity
6. Change any related passwords

#### **Signs of Compromise:**
- Unexpected trades in your account
- Unusual API usage patterns
- Account access from unknown IPs
- Email notifications about API key usage

### **Development Best Practices:**

#### **Local Development:**
```bash
# Copy template and fill in your keys
cp .env.example .env

# Edit .env with your actual keys
# NEVER commit .env file
```

#### **Team Development:**
- Each developer should have their own API keys
- Use separate development/sandbox accounts
- Share `.env.example` template, not actual `.env`
- Document required permissions for each API

### **Monitoring & Auditing:**

#### **Regular Security Checks:**
- Review API key usage logs monthly
- Monitor for unusual trading activity
- Check file permissions quarterly
- Update dependencies regularly

#### **Logging Security:**
- Log API key usage (but not the keys themselves)
- Monitor failed authentication attempts
- Set up alerts for suspicious activity
- Regular backup of security logs

### **Emergency Contacts:**

#### **Zerodha Support:**
- Email: support@zerodha.com
- Phone: +91 80 4040 2020
- Emergency: Use web portal to disable API access

#### **Finnhub Support:**  
- Email: support@finnhub.io
- Portal: https://finnhub.io/contact

---

## 🚨 **Remember: Your API keys = Your money!**

**Treat them like your bank account details. When in doubt, regenerate them.**

**Report security issues immediately to: [your-security-email]**