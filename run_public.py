"""
run_public.py — Starts Flask + ngrok tunnel for public access.
Double-click run_public.bat to launch this automatically.
"""

import sys
import time
import threading
import webbrowser

PORT = 5000

def start_flask():
    """Run the Flask development server."""
    from app import app
    app.run(host='0.0.0.0', port=PORT, debug=False, use_reloader=False)


def start_ngrok_tunnel():
    """Start ngrok tunnel and print the public URL."""
    try:
        from pyngrok import ngrok, conf
        
        # Give Flask a moment to start
        time.sleep(2)
        
        print()
        print("  ╔══════════════════════════════════════════════════════╗")
        print("  ║         BLUETECH ENGINEER — PUBLIC MODE ACTIVE        ║")
        print("  ╠══════════════════════════════════════════════════════╣")
        
        try:
            # Open tunnel on Flask port
            tunnel = ngrok.connect(PORT, bind_tls=True)
            public_url = tunnel.public_url
            
            print("  ║                                                      ║")
            print(f"  ║  🌐 PUBLIC URL:                                      ║")
            print(f"  ║     {public_url:<50} ║")
            print("  ║                                                      ║")
            print("  ║  📱 Share this link with customers — works on:       ║")
            print("  ║     ✅ Mobile phones  ✅ Tablets  ✅ Computers        ║")
            print("  ║                                                      ║")
            print("  ║  🔐 Admin Login:                                     ║")
            print("  ║     Email:    admin@bluetech.com                     ║")
            print("  ║     Password: Admin@1234                             ║")
            print("  ║                                                      ║")
            print("  ║  ⚠️  Keep this window OPEN to stay online            ║")
            print("  ║  ⚠️  Press Ctrl+C to stop                            ║")
            print("  ╚══════════════════════════════════════════════════════╝")
            print()
            
            # Open admin dashboard in local browser for convenience
            webbrowser.open(f'http://localhost:{PORT}')
            
            # Keep the tunnel alive
            ngrok_process = ngrok.get_ngrok_process()
            ngrok_process.proc.wait()
            
        except Exception as e:
            print(f"  ║  ⚠️  ngrok error: {e}")
            print("  ║")
            print("  ║  Tip: Sign up free at https://dashboard.ngrok.com")
            print("  ║  Then run: ngrok config add-authtoken YOUR_TOKEN")
            print("  ╚══════════════════════════════════════════════════════╝")
            print()
            print(f"  Local URL still works: http://localhost:{PORT}")
            print()
            
    except ImportError:
        print("\n[ERROR] pyngrok not installed. Run: pip install pyngrok")


if __name__ == '__main__':
    print()
    print("  Starting BlueTech Engineer in PUBLIC mode...")
    print(f"  Flask running on port {PORT}")
    print()

    # Start Flask in a background thread
    flask_thread = threading.Thread(target=start_flask, daemon=True)
    flask_thread.start()

    # Start ngrok in main thread (blocks until Ctrl+C)
    try:
        start_ngrok_tunnel()
    except KeyboardInterrupt:
        print()
        print("  Server stopped. Goodbye!")
        sys.exit(0)
