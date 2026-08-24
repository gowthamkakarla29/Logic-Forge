# Share the Boolean Logic Analyzer from your laptop

## Same Wi-Fi / same LAN

1. Keep your real Gemini key only in `backend/.env`.
2. Double-click `start-lan.bat` (or run it from Command Prompt).
3. In a third Command Prompt run `ipconfig`.
4. Find your Wi-Fi adapter's **IPv4 Address**, e.g. `192.168.1.23`.
5. Your friend, while connected to the same Wi-Fi, opens:

   `http://192.168.1.23:5173`

The Vite frontend is exposed on the LAN and proxies `/api` requests to the FastAPI backend on your laptop, so your Gemini key remains server-side.

### If Windows Firewall asks
Allow **Node.js** on **Private networks**. Do not enable Public networks unless you understand the risk.

### If the friend still cannot connect
- Verify both devices are on the same Wi-Fi.
- Make sure the two terminal windows opened by `start-lan.bat` are still running.
- Test `http://YOUR-IPV4:5173` from your own laptop first.
- Some college/guest Wi-Fi networks use client isolation, which prevents devices from connecting to one another. In that case LAN hosting will not work even when your code is correct.

## Friend is on another network / the public internet
Do not expose the development servers directly with router port-forwarding. For the final submission, deploy the frontend and backend publicly (Vercel + Render/Railway), which is the planned Phase 8 deployment.
