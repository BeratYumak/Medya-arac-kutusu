#!/usr/bin/env python3
"""
Video Downloader CLI - YouTube, Instagram, LinkedIn
yt-dlp tabanlı çoklu platform video indirme aracı.
"""

import sys
import os
import glob
import yt_dlp
from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt, IntPrompt
from rich.panel import Panel
from rich.progress import Progress, BarColumn, DownloadColumn, TransferSpeedColumn, TimeRemainingColumn
from pillow_heif import register_heif_opener
from PIL import Image

register_heif_opener()

console = Console()

SUPPORTED_PLATFORMS = {
    "youtube.com": "YouTube",
    "youtu.be": "YouTube",
    "instagram.com": "Instagram",
    "linkedin.com": "LinkedIn",
    "www.youtube.com": "YouTube",
    "www.instagram.com": "Instagram",
    "www.linkedin.com": "LinkedIn",
    "m.youtube.com": "YouTube",
}


HEIC_OUTPUT_FORMATS = ["JPEG", "PNG", "WEBP"]


def convert_heic():
    """HEIC/HEIF dosyalarını seçilen formata dönüştür."""
    console.print(
        Panel(
            "[bold magenta]iPhone Fotoğraf (HEIC) Dönüştürücü[/]",
            border_style="magenta",
        )
    )

    # Kaynak seçimi: dosya mı klasör mü
    source = Prompt.ask(
        "\n[bold yellow]HEIC dosya veya klasör yolu girin[/]"
    ).strip().strip("'\"")

    if not os.path.exists(source):
        console.print("[red]Dosya veya klasör bulunamadı.[/]")
        return

    # Dosyaları topla
    if os.path.isfile(source):
        files = [source]
    else:
        files = glob.glob(os.path.join(source, "**", "*.heic"), recursive=True)
        files += glob.glob(os.path.join(source, "**", "*.HEIC"), recursive=True)
        files += glob.glob(os.path.join(source, "**", "*.heif"), recursive=True)
        files += glob.glob(os.path.join(source, "**", "*.HEIF"), recursive=True)
        files = list(set(files))  # tekrarları kaldır

    if not files:
        console.print("[red]HEIC/HEIF dosyası bulunamadı.[/]")
        return

    console.print(f"[green]{len(files)} dosya bulundu.[/]")

    # Format seçimi
    table = Table(title="Çıktı Formatı", show_lines=True)
    table.add_column("#", style="bold cyan", justify="center", width=4)
    table.add_column("Format", style="bold white")
    for i, fmt in enumerate(HEIC_OUTPUT_FORMATS, 1):
        table.add_row(str(i), fmt)
    console.print(table)

    while True:
        choice = IntPrompt.ask(
            f"[bold yellow]Format seçin (1-{len(HEIC_OUTPUT_FORMATS)})[/]",
            default=1,
        )
        if 1 <= choice <= len(HEIC_OUTPUT_FORMATS):
            break
        console.print("[red]Geçersiz seçim.[/]")

    out_format = HEIC_OUTPUT_FORMATS[choice - 1]
    ext = out_format.lower()
    if ext == "jpeg":
        ext = "jpg"

    # Çıktı dizini
    output_dir = Prompt.ask(
        "[bold yellow]Çıktı dizini[/]",
        default=os.path.join(os.path.expanduser("~"), "converted"),
    )
    os.makedirs(output_dir, exist_ok=True)

    # Dönüştür
    success = 0
    for filepath in files:
        try:
            img = Image.open(filepath)
            basename = os.path.splitext(os.path.basename(filepath))[0]
            out_path = os.path.join(output_dir, f"{basename}.{ext}")

            if out_format == "JPEG":
                img = img.convert("RGB")

            img.save(out_path, out_format, quality=95)
            console.print(f"  [green]✓[/] {os.path.basename(filepath)} → {basename}.{ext}")
            success += 1
        except Exception as e:
            console.print(f"  [red]✗[/] {os.path.basename(filepath)}: {e}")

    console.print(f"\n[bold green]{success}/{len(files)} dosya dönüştürüldü → {output_dir}[/]")


def detect_platform(url: str) -> str | None:
    """URL'den platformu tespit et."""
    from urllib.parse import urlparse
    try:
        parsed = urlparse(url)
        host = parsed.hostname or ""
        for domain, name in SUPPORTED_PLATFORMS.items():
            if domain in host:
                return name
    except Exception:
        pass
    return None


def fetch_formats(url: str) -> list[dict]:
    """Video için mevcut formatları getir."""
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
    return info.get("formats", []), info


def build_quality_options(formats: list[dict], info: dict) -> list[dict]:
    """Kullanıcıya sunulacak indirme seçeneklerini oluştur."""
    options = []
    seen = set()


    # 1) Video+Ses birleşik formatlar (en güvenilir)
    for f in formats:
        vcodec = f.get("vcodec", "none")
        acodec = f.get("acodec", "none")
        height = f.get("height")
        ext = f.get("ext", "?")
        format_id = f.get("format_id", "")

        if vcodec != "none" and acodec != "none" and height:
            key = f"{height}p-{ext}"
            if key not in seen:
                seen.add(key)
                filesize = f.get("filesize") or f.get("filesize_approx")
                options.append({
                    "label": f"{height}p ({ext}) - Video+Ses",
                    "format_spec": format_id,
                    "height": height,
                    "ext": ext,
                    "filesize": filesize,
                    "type": "merged",
                })

    # 2) Ayrı video+ses birleştirme seçenekleri (YouTube için)
    video_formats = []
    for f in formats:
        vcodec = f.get("vcodec", "none")
        acodec = f.get("acodec", "none")
        height = f.get("height")
        ext = f.get("ext", "?")
        format_id = f.get("format_id", "")

        if vcodec != "none" and acodec == "none" and height:
            key = f"merge-{height}p"
            if key not in seen:
                seen.add(key)
                filesize = f.get("filesize") or f.get("filesize_approx")
                video_formats.append({
                    "format_id": format_id,
                    "height": height,
                    "ext": ext,
                    "filesize": filesize,
                })

    for vf in video_formats:
        options.append({
            "label": f"{vf['height']}p (mp4) - En İyi Ses ile Birleştir",
            "format_spec": f"bestvideo[height={vf['height']}][vcodec^=avc1]+bestaudio[acodec^=mp4a]/bestvideo[height={vf['height']}]+bestaudio/best[height={vf['height']}]",
            "height": vf["height"],
            "ext": "mp4",
            "filesize": vf["filesize"],
            "type": "merge",
        })

    # 3) Sadece ses seçeneği
    audio_formats = [f for f in formats if f.get("acodec", "none") != "none" and f.get("vcodec", "none") == "none"]
    if audio_formats:
        options.append({
            "label": "Sadece Ses (mp3)",
            "format_spec": "bestaudio/best",
            "height": 0,
            "ext": "mp3",
            "filesize": None,
            "type": "audio",
        })

    # Eğer hiç seçenek yoksa en iyi kaliteyi sun
    if not options:
        options.append({
            "label": "En İyi Kalite (otomatik)",
            "format_spec": "best",
            "height": 9999,
            "ext": "mp4",
            "filesize": None,
            "type": "best",
        })

    # Yüksekliğe göre sırala (yüksekten düşüğe), ses en sonda
    options.sort(key=lambda x: (x["type"] == "audio", -x["height"]))

    # Tekrar eden çözünürlükleri temizle - merge olanları tercih et
    final_options = []
    final_seen = set()
    for opt in options:
        if opt["type"] == "audio":
            final_options.append(opt)
            continue
        key = opt["height"]
        if key not in final_seen:
            final_seen.add(key)
            final_options.append(opt)

    return final_options


def format_size(size_bytes: int | None) -> str:
    """Dosya boyutunu okunabilir formata çevir."""
    if not size_bytes:
        return "Bilinmiyor"
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def display_options(options: list[dict]) -> None:
    """Seçenekleri tablo olarak göster."""
    table = Table(title="İndirme Seçenekleri", show_lines=True)
    table.add_column("#", style="bold cyan", justify="center", width=4)
    table.add_column("Kalite", style="bold white", min_width=20)
    table.add_column("Format", style="green", justify="center")
    table.add_column("Tahmini Boyut", style="yellow", justify="right")

    for i, opt in enumerate(options, 1):
        table.add_row(
            str(i),
            opt["label"],
            opt["ext"].upper(),
            format_size(opt["filesize"]),
        )

    console.print(table)


def download_video(url: str, option: dict, output_dir: str) -> None:
    """Seçilen formatta videoyu indir."""
    ydl_opts = {
        "format": option["format_spec"],
        "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
        "quiet": True,
        "no_warnings": True,
        "merge_output_format": "mp4" if option["type"] in ("merge", "merged") else None,
    }

    if option["type"] == "audio":
        ydl_opts["postprocessors"] = [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }]
    elif option["type"] in ("merge", "merged"):
        # VP9/WebM codec siyah ekran sorununu önlemek için H.264'e dönüştür
        ydl_opts["postprocessors"] = [{
            "key": "FFmpegVideoConvertor",
            "preferedformat": "mp4",
        }]
        ydl_opts["postprocessor_args"] = {
            "FFmpegVideoConvertor": ["-c:v", "libx264", "-c:a", "aac", "-movflags", "+faststart"]
        }

    # None değerleri temizle
    ydl_opts = {k: v for k, v in ydl_opts.items() if v is not None}

    progress = Progress(
        "[progress.description]{task.description}",
        BarColumn(bar_width=40),
        "[progress.percentage]{task.percentage:>3.0f}%",
        DownloadColumn(),
        TransferSpeedColumn(),
        TimeRemainingColumn(),
        console=console,
    )

    task_id = None

    def progress_hook(d):
        nonlocal task_id
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            downloaded = d.get("downloaded_bytes", 0)
            if task_id is None:
                task_id = progress.add_task("İndiriliyor", total=total)
                progress.start()
            if total:
                progress.update(task_id, completed=downloaded, total=total)
        elif d["status"] == "finished":
            if task_id is not None:
                progress.update(task_id, completed=progress.tasks[task_id].total)
                progress.stop()
            console.print("[bold green]✓ İndirme tamamlandı![/]")

    ydl_opts["progress_hooks"] = [progress_hook]

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])


def video_download_flow():
    """Video indirme akışı."""
    # URL al
    while True:
        url = Prompt.ask("\n[bold yellow]Video URL'sini girin[/]").strip()
        if not url:
            console.print("[red]URL boş olamaz.[/]")
            continue

        platform = detect_platform(url)
        if not platform:
            console.print("[red]Desteklenmeyen platform. YouTube, Instagram veya LinkedIn linki girin.[/]")
            continue

        console.print(f"[green]Platform: {platform}[/]")
        break

    # Formatları getir
    console.print("\n[dim]Format bilgileri alınıyor...[/]")
    try:
        formats, info = fetch_formats(url)
    except Exception as e:
        console.print(f"[bold red]Hata: Video bilgileri alınamadı.[/]\n[red]{e}[/]")
        return

    title = info.get("title", "Bilinmeyen Video")
    duration = info.get("duration")
    duration_str = f"{duration // 60}:{duration % 60:02d}" if duration else "?"

    console.print(
        Panel(
            f"[bold]{title}[/]\n[dim]Süre: {duration_str}[/]",
            title="Video Bilgisi",
            border_style="blue",
        )
    )

    # Seçenekleri oluştur ve göster
    options = build_quality_options(formats, info)
    if not options:
        console.print("[red]Bu video için indirme seçeneği bulunamadı.[/]")
        return

    display_options(options)

    # Kullanıcı seçimi
    while True:
        try:
            choice = IntPrompt.ask(
                f"\n[bold yellow]Seçiminiz (1-{len(options)})[/]",
                default=1,
            )
            if 1 <= choice <= len(options):
                break
            console.print(f"[red]1 ile {len(options)} arasında bir sayı girin.[/]")
        except (ValueError, KeyboardInterrupt):
            console.print("\n[yellow]İptal edildi.[/]")
            return

    selected = options[choice - 1]
    console.print(f"\n[green]Seçilen: {selected['label']}[/]")

    # İndirme dizini
    output_dir = Prompt.ask(
        "[bold yellow]İndirme dizini[/]",
        default=os.path.join(os.path.expanduser("~"), "Downloads"),
    )
    os.makedirs(output_dir, exist_ok=True)

    # İndir
    console.print()
    try:
        download_video(url, selected, output_dir)
    except Exception as e:
        console.print(f"[bold red]İndirme hatası:[/] {e}")
        return

    console.print(f"\n[bold green]Dosya kaydedildi: {output_dir}[/]")


def main():
    console.print(
        Panel(
            "[bold cyan]Medya Araç Kutusu[/]\n"
            "[dim]Video İndirme • HEIC Dönüştürme[/]",
            border_style="cyan",
            padding=(1, 2),
        )
    )

    while True:
        # Ana menü
        table = Table(title="Ne yapmak istiyorsunuz?", show_lines=True)
        table.add_column("#", style="bold cyan", justify="center", width=4)
        table.add_column("İşlem", style="bold white", min_width=30)

        table.add_row("1", "📥  Video İndir (YouTube / Instagram / LinkedIn)")
        table.add_row("2", "📷  iPhone Fotoğraf Dönüştür (HEIC → JPG/PNG/WEBP)")
        table.add_row("0", "🚪  Çıkış")

        console.print()
        console.print(table)

        choice = Prompt.ask("\n[bold yellow]Seçiminiz[/]", default="1").strip()

        if choice == "1":
            video_download_flow()
        elif choice == "2":
            convert_heic()
        elif choice == "0":
            console.print("[bold cyan]Görüşürüz! 👋[/]")
            break
        else:
            console.print("[red]Geçersiz seçim.[/]")


if __name__ == "__main__":
    main()
