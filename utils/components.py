"""
Reusable HTML/CSS/JS snippets rendered via st.components.v1.html / st.markdown.
Keeping these as functions keeps app.py readable.
"""
import random
import time


def countdown_timer_html(end_timestamp_ms: int) -> str:
    """A flashing rolling countdown bar for the top-of-page mega deal."""
    return f"""
    <div id="deal-timer" style="
        background: linear-gradient(90deg,#CC0C39,#a10a2d);
        color:#fff; text-align:center; padding:9px 6px; font-family:Arial, sans-serif;
        font-weight:700; letter-spacing:.5px; border-radius:4px; margin-bottom:8px;
        box-shadow:0 2px 6px rgba(0,0,0,.25); animation:flashglow 1.4s infinite;">
        ⚡ MEGA ELECTRONICS SALE ENDS IN&nbsp;
        <span id="cd-h">00</span>h :
        <span id="cd-m">00</span>m :
        <span id="cd-s">00</span>s ⚡
    </div>
    <style>
    @keyframes flashglow {{
        0%   {{ box-shadow:0 0 4px rgba(255,80,80,.4); }}
        50%  {{ box-shadow:0 0 18px rgba(255,80,80,.9); }}
        100% {{ box-shadow:0 0 4px rgba(255,80,80,.4); }}
    }}
    </style>
    <script>
    (function() {{
        var end = {end_timestamp_ms};
        function tick() {{
            var now = new Date().getTime();
            var dist = end - now;
            if (dist < 0) dist = 0;
            var h = Math.floor(dist / (1000*60*60));
            var m = Math.floor((dist % (1000*60*60)) / (1000*60));
            var s = Math.floor((dist % (1000*60)) / 1000);
            var hEl = document.getElementById("cd-h");
            var mEl = document.getElementById("cd-m");
            var sEl = document.getElementById("cd-s");
            if (hEl) hEl.textContent = String(h).padStart(2,'0');
            if (mEl) mEl.textContent = String(m).padStart(2,'0');
            if (sEl) sEl.textContent = String(s).padStart(2,'0');
        }}
        tick();
        setInterval(tick, 1000);
    }})();
    </script>
    """


def confetti_and_crackers_html() -> str:
    """Fires confetti + firework 'crackers' burst — used on order success."""
    return """
    <canvas id="confetti-canvas" style="position:fixed;top:0;left:0;pointer-events:none;
        width:100%;height:100%;z-index:9999;"></canvas>
    <script src="https://cdn.jsdelivr.net/npm/canvas-confetti@1.9.2/dist/confetti.browser.min.js"></script>
    <script>
    (function(){
        var canvas = document.getElementById('confetti-canvas');
        var myConfetti = confetti.create(canvas, {resize:true, useWorker:true});
        var duration = 2.5 * 1000;
        var end = Date.now() + duration;
        (function frame(){
            myConfetti({ particleCount: 6, angle: 60, spread: 65, origin: {x:0} , colors:['#FF9900','#CC0C39','#febd69','#146eb4']});
            myConfetti({ particleCount: 6, angle: 120, spread: 65, origin: {x:1}, colors:['#FF9900','#CC0C39','#febd69','#146eb4']});
            if (Date.now() < end) requestAnimationFrame(frame);
        })();
        myConfetti({ particleCount: 160, spread: 100, origin: {y:0.5}, startVelocity: 45 });
    })();
    </script>
    """


def spin_wheel_html(segments: list, key: str) -> str:
    """A visual spin-the-wheel coupon game. segments = list of label strings."""
    n = len(segments)
    seg_angle = 360 / n
    colors = ["#FF9900", "#146eb4", "#CC0C39", "#febd69", "#2e7d32", "#6a1b9a"]
    gradient_parts = []
    for i in range(n):
        c = colors[i % len(colors)]
        gradient_parts.append(f"{c} {i*seg_angle}deg {(i+1)*seg_angle}deg")
    gradient = ", ".join(gradient_parts)

    labels_html = ""
    for i, seg in enumerate(segments):
        rot = seg_angle * i + seg_angle / 2
        labels_html += f"""<div style="position:absolute; width:100%; height:100%;
            transform:rotate({rot}deg); display:flex; justify-content:center;">
            <span style="margin-top:14px; font-size:11px; font-weight:700; color:#fff;
                transform:rotate(90deg); text-shadow:0 1px 2px rgba(0,0,0,.5);">{seg}</span>
        </div>"""

    return f"""
    <div style="display:flex; flex-direction:column; align-items:center; font-family:Arial, sans-serif;">
      <div style="position:relative; width:220px; height:220px;">
        <div id="wheel-{key}" style="width:220px; height:220px; border-radius:50%;
            background:conic-gradient({gradient}); position:relative;
            border:6px solid #232f3e; box-shadow:0 4px 14px rgba(0,0,0,.35);
            transition: transform 4s cubic-bezier(.17,.67,.32,1.28);">
            {labels_html}
        </div>
        <div style="position:absolute; top:-14px; left:50%; transform:translateX(-50%);
            width:0; height:0; border-left:12px solid transparent; border-right:12px solid transparent;
            border-top:20px solid #CC0C39; z-index:5;"></div>
      </div>
      <button id="spin-btn-{key}" style="margin-top:16px; background:#FF9900; border:none;
          padding:10px 26px; border-radius:20px; font-weight:700; cursor:pointer;
          box-shadow:0 3px 6px rgba(0,0,0,.25); font-size:14px;">🎡 SPIN FOR A COUPON</button>
      <p id="wheel-result-{key}" style="margin-top:10px; font-weight:700; font-size:15px; min-height:20px;"></p>
    </div>
    <script>
    (function() {{
        var segments = {segments!r};
        var wheel = document.getElementById("wheel-{key}");
        var btn = document.getElementById("spin-btn-{key}");
        var result = document.getElementById("wheel-result-{key}");
        var spinning = false;
        btn.addEventListener("click", function() {{
            if (spinning) return;
            spinning = true;
            var segAngle = 360 / segments.length;
            var chosen = Math.floor(Math.random() * segments.length);
            var extraSpins = 5 * 360;
            var target = extraSpins + (360 - (chosen * segAngle + segAngle/2));
            wheel.style.transform = "rotate(" + target + "deg)";
            result.textContent = "";
            setTimeout(function() {{
                result.textContent = "🎉 You won: " + segments[chosen] + "!";
                spinning = false;
            }}, 4100);
        }});
    }})();
    </script>
    """


def sound_ping_html(sound_url: str, unique_key: str) -> str:
    """Autoplays a short sound effect once. unique_key must change to force replay."""
    return f"""
    <audio autoplay style="display:none;">
        <source src="{sound_url}" type="audio/ogg">
    </audio>
    <!-- nonce: {unique_key} -->
    """


def ad_banner_html() -> str:
    """A rotating Amazon-style promotional banner strip."""
    ads = [
        ("🔥 Flat 30% OFF on WiFi 6 Routers — today only!", "#146eb4"),
        ("📱 Trade in your old phone, get instant cashback!", "#CC0C39"),
        ("🎧 Buy 1 Get 10% off on all Audio accessories!", "#2e7d32"),
        ("💳 5% Instant Discount with TechMart Card!", "#6a1b9a"),
    ]
    slides = ""
    for i, (text, color) in enumerate(ads):
        slides += f"""<div class="ad-slide" style="background:{color};">{text}</div>"""

    return f"""
    <style>
    .ad-carousel {{ position:relative; overflow:hidden; height:46px; border-radius:6px;
        margin-bottom:10px; box-shadow:0 2px 6px rgba(0,0,0,.2); }}
    .ad-slide {{ position:absolute; width:100%; height:100%; color:#fff; display:flex;
        align-items:center; justify-content:center; font-weight:700; font-family:Arial;
        font-size:14px; opacity:0; animation:adfade 12s infinite; }}
    .ad-slide:nth-child(1) {{ animation-delay:0s; }}
    .ad-slide:nth-child(2) {{ animation-delay:3s; }}
    .ad-slide:nth-child(3) {{ animation-delay:6s; }}
    .ad-slide:nth-child(4) {{ animation-delay:9s; }}
    @keyframes adfade {{
        0% {{ opacity:0; }}
        3% {{ opacity:1; }}
        22% {{ opacity:1; }}
        27% {{ opacity:0; }}
        100% {{ opacity:0; }}
    }}
    </style>
    <div class="ad-carousel">{slides}</div>
    """


def scroll_to_html(anchor_id: str) -> str:
    """Smooth-scrolls the parent page to a given anchor id — used for left-to-right sync."""
    return f"""
    <script>
    (function() {{
        var target = window.parent.document.getElementById("{anchor_id}");
        if (target) {{ target.scrollIntoView({{behavior:"smooth", block:"center"}}); }}
    }})();
    </script>
    """
