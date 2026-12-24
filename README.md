# flabs-site-audit

Zero-dependency Python CLI to audit any website across **4 core dimensions** in seconds:
- **JSON-LD & Social SEO** (`application/ld+json`, OpenGraph, Canonical)
- **AI Crawlers & Sitemap** (`/robots.txt` + `/sitemap.xml` validation)
- **HTTP Security Headers** (`HSTS`, `CSP`, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`)
- **WCAG Quick Accessibility** (`<html lang>`, `<img alt>`, `<main>` landmark)

🌐 **Try the Free 5-in-1 Web Dashboard (with EU AI Act & EmpCo screening)**:  
https://eu-compliance-suite-api-w9d7.vercel.app/site-audit

🤖 **Free Remote MCP Server (9 Read-Only Tools)**:  
`https://eu-compliance-suite-api-w9d7.vercel.app/mcp`

⚡ **Batch-Automate 100+ Sites on Apify Store ($0.01–$0.02/site)**:  
https://apify.com/deft_pumice

## Usage

```bash
python3 flabs_site_audit.py https://stripe.com --md
python3 flabs_site_audit.py https://example.com
```

MIT License — F Labs.
