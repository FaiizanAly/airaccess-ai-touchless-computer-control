# Prompt for the UI phase

Read AGENTS.md first and apply it to every edit. Inspect the current working version before starting. Implement the desktop UI in PySide6, keeping the tested gesture rules in core.py. Separate the camera loop from the Qt event loop. Use a worker for tracking and signals for preview, cursor state, active mode and errors. Keep one camera session and release it on exit. Do not enable OS control automatically.

Create an original, Apple-inspired Windows interface with clear typography, quiet spacing and restrained colour. Use a subtle blue and dusk background, a large live preview, a compact mode selector and an always-visible pause control. Show tracking status in words and include keyboard navigation, high contrast, reduced transparency and reduced motion. Avoid decorative clutter. Only expose implemented features.

For glass surfaces, sample the background behind the panel, blur it, then slightly displace the sampled pixels along curved edges to produce visible refraction. Use subtle highlights and soft shadows. Keep labels and the camera feed crisp. Cache static backgrounds. Offer a simple opaque fallback for weak hardware. Test refraction over a visible background pattern and compare tracking latency with effects on and off on an 8 GB Intel Iris Xe laptop.

Implement changes directly in this project. Run the existing tests. Report modified files, Windows launch steps, and any visual or hardware checks still pending.
