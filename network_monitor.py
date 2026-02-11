import flet as ft
import asyncio
import platform
import webbrowser
import subprocess
import ssl
import os
from datetime import datetime

# Fix SSL certificate verification error for corporate networks
ssl._create_default_https_context = ssl._create_unverified_context

# ==========================================
# CONFIGURATION DATA
# ==========================================
NETWORK_TARGETS = [
    {"name": "กกม.บก.ชอ. (Main VLan)", "ip": "10.227.23.200", "vlan": "DPD .200"},
    {"name": "คลังพัสดุ", "ip": "10.227.23.199", "vlan": "VLAN 161"},
    {"name": "กองพัสดุเชื่อเพลิง", "ip": "10.227.23.201", "vlan": "VLAN 42"},
    {"name": "กองวิทยาการ", "ip": "10.227.23.215", "vlan": "L2-KorWorKor"},
    {"name": "กองโรงงาน", "ip": "10.227.23.203", "vlan": "VLAN 161"},
    {"name": "กองพัสดุ", "ip": "10.227.23.204", "vlan": "VLAN 17"},
    {"name": "แผนกจัดหา", "ip": "10.227.23.205", "vlan": "VLAN 42"},
    {"name": "บก.ชอ. ตัวที่ 1", "ip": "10.227.23.206", "vlan": "Vlan 18"},
    {"name": "บก.ชอ. ตัวที่ 2", "ip": "10.227.23.208", "vlan": "Vlan 18"},
    {"name": "ฝ่ายช่างโยธา", "ip": "10.227.23.207", "vlan": "VLAN 20"},
    {"name": "โรง9", "ip": "10.227.23.210", "vlan": "VLAN 40"},
    {"name": "กองกำลังพล", "ip": "10.227.23.211", "vlan": "Vlan 16"},
    # {"name": "School-ATD", "ip": "10.227.23.212", "vlan": "Vlan 19"},
    # {"name": "Finance", "ip": "10.227.23.213", "vlan": "Vlan 42"},
]

WEB_LINKS = [
    {"name": "Login RTAF", "url": "http://1.1.20.20/"},
    {"name": "RTAF Store", "url": "https://store.rtaf.mi.th/"},
    {"name": "เว็บไซต์ ชอ.", "url": "https://dae.rtaf.mi.th/home"},
    {"name": "RTAF Mail", "url": "https://mail.rtaf.mi.th/"},
    {"name": "ระบบบริหารกำลังพล", "url": "http://10.229.22.5/Personnel/"},
    {"name": "LMIS", "url": "https://lmis.rtaf.mi.th/lmisweb/"},
    {"name": "e-Admin", "url": "http://e-admin.is.rtaf.mi.th/iwebflow/"},
    {"name": "Speedtest", "url": "https://speedtest.adslthailand.com/"},
]

# ==========================================
# LOGIC
# ==========================================

async def ping_ip(ip):
    """Pings an IP address asynchronously and returns True if successful."""
    try:
        param = '-n' if platform.system().lower() == 'windows' else '-c'
        timeout_param = '-w' if platform.system().lower() == 'windows' else '-W'
        command = ['ping', param, '1', timeout_param, '2000', ip]

        # Use CREATE_NO_WINDOW to hide CMD window on Windows
        if platform.system().lower() == 'windows':
            proc = await asyncio.create_subprocess_exec(
                *command,
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
        else:
            proc = await asyncio.create_subprocess_exec(
                *command,
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL
            )

        await proc.wait()
        return proc.returncode == 0
    except Exception:
        return False

# ==========================================
# MAIN APPLICATION
# ==========================================

async def main(page: ft.Page):
    page.title = "DAE Network Monitor"
    page.theme_mode = "dark"
    page.padding = 20
    page.window.width = 420
    page.window.height = 1000
    page.window.min_width = 350
    page.window.min_height = 500
    page.bgcolor = "#1a1a2e"
    page.scroll = "auto"

    # Set font to Prompt (local TTF files in fonts/ directory)
    page.fonts = {
        "Prompt": "fonts/Prompt-Regular.ttf",
        "Prompt Bold": "fonts/Prompt-Bold.ttf",
        "Prompt Medium": "fonts/Prompt-Medium.ttf",
        "Prompt SemiBold": "fonts/Prompt-SemiBold.ttf",
        "Prompt Light": "fonts/Prompt-Light.ttf",
    }
    page.theme = ft.Theme(font_family="Prompt")

    # Store status indicators for updating
    status_indicators = {}

    # Create datetime display
    datetime_text = ft.Text(
        datetime.now().strftime("%d/%m/%Y - %H:%M:%S"),
        size=14,
        color="#4fc3f7",
        weight="w500",
    )

    # Create network status rows with View button
    network_rows = []
    for target in NETWORK_TARGETS:
        # Create status circle
        status_circle = ft.Container(
            width=12,
            height=12,
            border_radius=6,
            bgcolor="grey",
        )
        status_indicators[target['ip']] = status_circle

        # Create View button to open CMD with ping
        def create_view_handler(ip, name):
            def on_click(e):
                try:
                    subprocess.Popen(
                        f'start cmd /k ping -t {ip}',
                        shell=True
                    )
                except Exception:
                    pass
            return on_click

        view_btn = ft.TextButton(
            content=ft.Text("View", size=11, color="#4fc3f7"),
            on_click=create_view_handler(target['ip'], target['name']),
            style=ft.ButtonStyle(padding=ft.Padding.symmetric(horizontal=8, vertical=0)),
        )

        # Create row with circle, name+info, and view button
        name_column = ft.Column(
            controls=[
                ft.Text(target['name'], size=14, color="white", weight="bold"),
                ft.Text(f"{target['ip']}  •  {target['vlan']}", size=10, color="#888888"),
            ],
            spacing=0,
            expand=True,
        )

        row = ft.Row(
            controls=[
                status_circle,
                name_column,
                view_btn,
            ],
            spacing=10,
        )
        network_rows.append(row)

    # Create web link items with checkbox and link button (2 columns)
    # Separate Speedtest from other links
    speedtest_link = None
    other_links = []
    for link in WEB_LINKS:
        if link["name"] == "Speedtest":
            speedtest_link = link
        else:
            other_links.append(link)

    link_items = []
    for link in other_links:
        # Checkbox for marking/selecting
        checkbox = ft.Checkbox(
            value=False,
            check_color="white",
            fill_color={
                ft.ControlState.DEFAULT: "#2a2a4e",
                ft.ControlState.HOVERED: "#3a3a5e",
                ft.ControlState.SELECTED: "#4fc3f7",
            }
        )

        # Link button
        link_btn = ft.TextButton(
            content=ft.Text(link["name"], size=12, color="#4fc3f7"),
            on_click=lambda e, url=link["url"]: webbrowser.open(url),
            style=ft.ButtonStyle(padding=0),
        )

        # Container with fixed width for alignment
        item = ft.Container(
            content=ft.Row(
                controls=[checkbox, link_btn],
                spacing=0,
            ),
            width=160,
        )
        link_items.append(item)

    # Create 4 rows with 2 items each (side by side)
    link_rows = []
    for i in range(0, len(link_items), 2):
        row_items = [link_items[i]]
        if i + 1 < len(link_items):
            row_items.append(link_items[i + 1])

        link_row = ft.Row(
            controls=row_items,
            spacing=10,
            alignment=ft.MainAxisAlignment.START,
        )
        link_rows.append(link_row)

    links_layout = ft.Column(
        controls=link_rows,
        spacing=0,
    )

    # Create Speedtest section - checkbox, link, and input fields in one row
    speedtest_checkbox = ft.Checkbox(
        value=False,
        check_color="white",
        fill_color={
            ft.ControlState.DEFAULT: "#2a2a4e",
            ft.ControlState.HOVERED: "#3a3a5e",
            ft.ControlState.SELECTED: "#4fc3f7",
        }
    )

    speedtest_btn = ft.TextButton(
        content=ft.Text("Speedtest", size=12, color="#4fc3f7"),
        on_click=lambda e: webbrowser.open(speedtest_link["url"]) if speedtest_link else None,
        style=ft.ButtonStyle(padding=0),
    )

    download_field = ft.TextField(
        label="DownLoad",
        hint_text="Mbps",
        width=80,
        height=38,
        text_size=11,
        label_style=ft.TextStyle(size=9),
        border_color="#4fc3f7",
        focused_border_color="#4fc3f7",
        color="white",
        content_padding=ft.Padding.symmetric(horizontal=8, vertical=2),
    )

    upload_field = ft.TextField(
        label="UpLoad",
        hint_text="Mbps",
        width=80,
        height=38,
        text_size=11,
        label_style=ft.TextStyle(size=9),
        border_color="#4fc3f7",
        focused_border_color="#4fc3f7",
        color="white",
        content_padding=ft.Padding.symmetric(horizontal=8, vertical=2),
    )

    # All in one row: checkbox + speedtest link + download + upload
    speedtest_section = ft.Row(
        controls=[
            speedtest_checkbox,
            speedtest_btn,
            ft.Container(width=10),
            download_field,
            upload_field,
        ],
        spacing=5,
        alignment=ft.MainAxisAlignment.START,
    )

    # Build the page layout
    page.add(
        ft.Text("DAE Network Monitor", size=28, weight="bold", color="#4fc3f7"),
        ft.Text("Real-time switching status monitoring system", size=12, color="grey"),
        ft.Divider(height=15, color="transparent"),
        ft.Row(
            controls=[
                ft.Text("Network Status", size=18, weight="bold", color="white"),
                ft.Container(width=20),
                ft.Icon(ft.Icons.ACCESS_TIME, color="#4fc3f7", size=16),
                datetime_text,
            ],
            alignment=ft.MainAxisAlignment.START,
        ),
        ft.Divider(height=8, color="transparent"),
        *network_rows,
        ft.Divider(height=15, color="transparent"),
        links_layout,
        ft.Divider(height=5, color="transparent"),
        speedtest_section,
    )

    # Update datetime function
    async def update_datetime():
        while True:
            try:
                datetime_text.value = datetime.now().strftime("%d/%m/%Y - %H:%M:%S")
                page.update()
            except Exception:
                pass
            await asyncio.sleep(1)

    # Monitoring function — ping all targets concurrently
    async def check_all():
        while True:
            try:
                # Ping all targets concurrently with asyncio.gather
                results = await asyncio.gather(
                    *[ping_ip(target['ip']) for target in NETWORK_TARGETS],
                    return_exceptions=True
                )

                for target, is_online in zip(NETWORK_TARGETS, results):
                    ip = target['ip']
                    if isinstance(is_online, Exception):
                        is_online = False

                    if is_online:
                        status_indicators[ip].bgcolor = "#00ff00"  # Green
                    else:
                        status_indicators[ip].bgcolor = "#ff0000"  # Red

                page.update()
            except Exception:
                pass

            await asyncio.sleep(3)

    # Start monitoring and datetime update
    asyncio.create_task(check_all())
    asyncio.create_task(update_datetime())

if __name__ == "__main__":
    # assets_dir points to the script's directory so Flet can find fonts/ folder
    script_dir = os.path.dirname(os.path.abspath(__file__))
    ft.run(main, assets_dir=script_dir)
