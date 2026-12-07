# NetAudio

Open https://<HA-IP>:4781 from your trusted local network. The default certificate is self-signed; verify its identity before trusting it. Select the Dante interface in the web UI. No routing preset is applied by this wrapper at startup. First compare discovery and subscriptions with Dante Controller. Do not expose this port to the internet. Host networking is required. Settings are stored in /data/netaudio. API documentation: https://netaudio.app/reference/.

This experimental add-on uses the upstream latest container and has not been runtime-tested on HAOS. The Supervisor watchdog is not configured in this release. NetAudio is unofficial and not endorsed by Audinate.
