# Network

- VCN `tickets-vcn` created with the "VCN with Internet Connectivity" wizard.
- Public subnet security list:
  - TCP 22 (SSH) — wizard default.
  - TCP 3000 (Grafana) — only from my own IP addresses (`<my-ip>/32`).
- The app listens on 127.0.0.1:8080 only, so it is never exposed to the internet.
- The server also runs firewalld, so port 3000 must be opened there too.