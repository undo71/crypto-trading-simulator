import hashlib
import json
import time
import random
import string
from flask import Flask, request, render_template_string, redirect, jsonify

app = Flask(__name__)

class Blok:
    def __init__(self, index, veri, onceki_hash):
        self.index = index
        self.zaman = time.time()
        self.veri = veri
        self.onceki_hash = onceki_hash
        self.nonce = 0
        self.hash = self.hash_hesapla()

    def hash_hesapla(self):
        blok_str = json.dumps({
            "index": self.index,
            "zaman": self.zaman,
            "veri": self.veri,
            "onceki_hash": self.onceki_hash,
            "nonce": self.nonce
        }, sort_keys=True)
        return hashlib.sha256(blok_str.encode()).hexdigest()

    def madencilik_yap(self, zorluk):
        hedef = "0" * zorluk
        while not self.hash.startswith(hedef):
            self.nonce += 1
            self.hash = self.hash_hesapla()

class Blockchain:
    def __init__(self):
        self.zincir = []
        self.bekleyen_islemler = []
        self.nftler = []
        self.cuzdanlar = {}
        self.zorluk = 3
        self.odul = 10.0
        self.fiyat_gecmisi = []
        self.canli_akis = []
        self.genesis_blok_olustur()
        self.fiyat_baslat()

    def genesis_blok_olustur(self):
        genesis = Blok(0, {"mesaj": "Genesis Blok - Van Coin Basladi!"}, "0")
        genesis.madencilik_yap(self.zorluk)
        self.zincir.append(genesis)

    def fiyat_baslat(self):
        fiyat = 1.0
        for i in range(20):
            fiyat += random.uniform(-0.1, 0.15)
            fiyat = max(0.1, fiyat)
            self.fiyat_gecmisi.append(round(fiyat, 4))

    def fiyat_guncelle(self):
        son = self.fiyat_gecmisi[-1]
        yeni = son + random.uniform(-0.05, 0.08)
        yeni = max(0.1, round(yeni, 4))
        self.fiyat_gecmisi.append(yeni)
        if len(self.fiyat_gecmisi) > 50:
            self.fiyat_gecmisi.pop(0)
        return yeni

    def son_blok(self):
        return self.zincir[-1]

    def cuzdan_olustur(self, isim, sifre):
        adres = "VC" + hashlib.sha256(f"{isim}{sifre}{time.time()}".encode()).hexdigest()[:16].upper()
        sifre_hash = hashlib.sha256(sifre.encode()).hexdigest()
        self.cuzdanlar[adres] = {"isim": isim, "sifre_hash": sifre_hash, "olusturma": time.strftime("%d/%m/%Y %H:%M")}
        self.akis_ekle(f"💼 Yeni cüzdan oluşturuldu: {isim} ({adres[:12]}...)")
        return adres

    def cuzdan_dogrula(self, adres, sifre):
        if adres not in self.cuzdanlar:
            return False
        return self.cuzdanlar[adres]["sifre_hash"] == hashlib.sha256(sifre.encode()).hexdigest()

    def islem_ekle(self, gonderen, alici, miktar):
        self.bekleyen_islemler.append({
            "gonderen": gonderen, "alici": alici,
            "miktar": miktar, "zaman": time.strftime("%d/%m/%Y %H:%M:%S")
        })
        self.akis_ekle(f"💸 {gonderen} → {alici}: {miktar} VC")
        return len(self.zincir) + 1

    def nft_mint(self, sahip, isim, aciklama):
        nft_id = "NFT" + hashlib.sha256(f"{isim}{sahip}{time.time()}".encode()).hexdigest()[:8].upper()
        nft = {"id": nft_id, "isim": isim, "aciklama": aciklama, "sahip": sahip,
               "zaman": time.strftime("%d/%m/%Y %H:%M"), "fiyat": round(random.uniform(0.5, 10.0), 2)}
        self.nftler.append(nft)
        self.islem_ekle("SISTEM", sahip, -1.0)
        self.akis_ekle(f"🎨 NFT Mint: {isim} → {sahip} (ID: {nft_id})")
        return nft

    def madencilik_yap(self, madenci_adresi):
        if not self.bekleyen_islemler:
            return None
        self.bekleyen_islemler.append({
            "gonderen": "SISTEM", "alici": madenci_adresi,
            "miktar": self.odul, "zaman": time.strftime("%d/%m/%Y %H:%M:%S")
        })
        yeni_blok = Blok(len(self.zincir), self.bekleyen_islemler, self.son_blok().hash)
        yeni_blok.madencilik_yap(self.zorluk)
        self.zincir.append(yeni_blok)
        self.bekleyen_islemler = []
        self.fiyat_guncelle()
        self.akis_ekle(f"⛏️ Blok #{yeni_blok.index} madenlendi! Ödül: {self.odul} VC → {madenci_adresi}")
        return yeni_blok

    def zincir_gecerli_mi(self):
        for i in range(1, len(self.zincir)):
            if self.zincir[i].hash != self.zincir[i].hash_hesapla(): return False
            if self.zincir[i].onceki_hash != self.zincir[i-1].hash: return False
        return True

    def bakiye_hesapla(self, adres):
        bakiye = 0
        for blok in self.zincir:
            if isinstance(blok.veri, list):
                for islem in blok.veri:
                    if islem["alici"] == adres: bakiye += islem["miktar"]
                    if islem["gonderen"] == adres: bakiye -= islem["miktar"]
        return round(bakiye, 2)

    def akis_ekle(self, mesaj):
        self.canli_akis.insert(0, {"mesaj": mesaj, "zaman": time.strftime("%H:%M:%S")})
        if len(self.canli_akis) > 20:
            self.canli_akis.pop()

van_coin = Blockchain()
van_coin.islem_ekle("SISTEM", "Ali", 100)
van_coin.islem_ekle("SISTEM", "Mehmet", 50)
van_coin.madencilik_yap("Madenci1")

HTML = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Van Coin</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/3.9.1/chart.min.js"></script>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: Arial; background: #0a0e1a; color: white; }
        .header { background: linear-gradient(135deg, #1a237e, #4a148c); padding: 20px 40px; display: flex; justify-content: space-between; align-items: center; }
        .header h1 { font-size: 22px; }
        .nav { display: flex; gap: 8px; }
        .nav a { color: white; text-decoration: none; background: rgba(255,255,255,0.15); padding: 8px 14px; border-radius: 6px; font-size: 13px; }
        .nav a:hover { background: rgba(255,255,255,0.25); }
        .container { max-width: 1100px; margin: 25px auto; padding: 0 20px; }
        .grid3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 15px; margin-bottom: 20px; }
        .grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-bottom: 20px; }
        .ozet { background: #1a1f35; border-radius: 10px; padding: 18px; text-align: center; border: 1px solid #2a2f45; }
        .ozet .sayi { font-size: 26px; font-weight: bold; color: #7c4dff; }
        .ozet .label { font-size: 12px; color: #888; margin-top: 4px; }
        .card { background: #1a1f35; border-radius: 10px; padding: 20px; border: 1px solid #2a2f45; margin-bottom: 20px; }
        .card h2 { color: #7c4dff; margin-bottom: 15px; font-size: 17px; }
        input { width: 100%; padding: 10px; background: #0d1117; border: 1px solid #2a2f45; border-radius: 6px; color: white; font-size: 14px; margin-top: 5px; margin-bottom: 10px; }
        label { font-size: 13px; color: #aaa; }
        .btn { padding: 11px 20px; border: none; border-radius: 6px; cursor: pointer; font-size: 14px; width: 100%; font-weight: bold; margin-top: 5px; }
        .btn-purple { background: #7c4dff; color: white; }
        .btn-green { background: #00e676; color: #000; }
        .btn-orange { background: #ff9100; color: #000; }
        .blok { background: #0d1117; border: 1px solid #7c4dff44; border-radius: 8px; padding: 15px; margin: 10px 0; }
        .blok-no { background: #7c4dff; color: white; padding: 3px 10px; border-radius: 20px; font-size: 12px; }
        .hash { font-family: monospace; font-size: 11px; color: #4fc3f7; word-break: break-all; background: #050a14; padding: 6px; border-radius: 4px; margin: 4px 0; }
        .islem-item { background: #0d1117; padding: 7px 12px; border-radius: 4px; margin: 3px 0; font-size: 13px; border-left: 3px solid #00e676; }
        .islem-item.sistem { border-left-color: #7c4dff; }
        .akis-item { padding: 8px 12px; border-bottom: 1px solid #1a2035; font-size: 13px; display: flex; justify-content: space-between; }
        .akis-zaman { color: #7c4dff; font-size: 11px; font-family: monospace; }
        .nft-kart { background: #0d1117; border: 1px solid #ff9100; border-radius: 8px; padding: 15px; margin: 8px 0; }
        .nft-id { font-family: monospace; font-size: 11px; color: #ff9100; }
        .fiyat-badge { background: #00e676; color: #000; padding: 2px 8px; border-radius: 10px; font-size: 12px; font-weight: bold; }
        .cuzdan-kart { background: #0d1117; border: 1px solid #4fc3f7; border-radius: 8px; padding: 15px; margin-top: 10px; }
        .adres { font-family: monospace; font-size: 12px; color: #4fc3f7; word-break: break-all; }
        .zincir-ok { text-align: center; color: #7c4dff44; font-size: 16px; }
    </style>
</head>
<body>
    <div class="header">
        <div>
            <h1>💎 Van Coin — Blockchain</h1>
            <p>Sıfırdan yazılmış Python blockchain | Zorluk: {{ zorluk }} | Ödül: {{ odul }} VC</p>
        </div>
        <div class="nav">
            <a href="/">🏠 Ana</a>
            <a href="/zincir">⛓️ Zincir</a>
            <a href="/nftler">🎨 NFT</a>
            <a href="/cuzdanlar">💼 Cüzdan</a>
        </div>
    </div>

    <div class="container">
        <div class="grid3">
            <div class="ozet"><div class="sayi">{{ blok_sayisi }}</div><div class="label">Toplam Blok</div></div>
            <div class="ozet"><div class="sayi" style="color:#00e676">{{ son_fiyat }} $</div><div class="label">Van Coin Fiyatı</div></div>
            <div class="ozet"><div class="sayi" style="color:#ff9100">{{ nft_sayisi }}</div><div class="label">Toplam NFT</div></div>
        </div>

        <div class="grid2">
            <!-- Fiyat Grafiği -->
            <div class="card">
                <h2>📈 Van Coin Fiyat Grafiği</h2>
                <canvas id="fiyatGrafik" height="150"></canvas>
            </div>

            <!-- Canlı Akış -->
            <div class="card">
                <h2>⚡ Canlı İşlem Akışı</h2>
                <div id="akis">
                    {% for a in akis %}
                    <div class="akis-item">
                        <span>{{ a.mesaj }}</span>
                        <span class="akis-zaman">{{ a.zaman }}</span>
                    </div>
                    {% endfor %}
                </div>
            </div>
        </div>

        <div class="grid2">
            <!-- İşlem Gönder -->
            <div class="card">
                <h2>💸 İşlem Gönder</h2>
                <form method="POST" action="/islem">
                    <label>Gönderen</label>
                    <input type="text" name="gonderen" placeholder="Ali veya cüzdan adresi">
                    <label>Alıcı</label>
                    <input type="text" name="alici" placeholder="Mehmet veya cüzdan adresi">
                    <label>Miktar (VC)</label>
                    <input type="number" name="miktar" placeholder="10" min="0.1" step="0.1">
                    <button class="btn btn-purple">📤 Gönder</button>
                </form>
            </div>

            <!-- Madencilik + Bakiye -->
            <div class="card">
                <h2>⛏️ Madencilik</h2>
                <form method="POST" action="/madencilik">
                    <label>Madenci Adresi</label>
                    <input type="text" name="madenci" placeholder="Adresin">
                    <button class="btn btn-green">⛏️ Madencilik Yap ({{ bekleyen }} bekleyen)</button>
                </form>
                <h2 style="margin-top:15px;">💰 Bakiye Sorgula</h2>
                <form method="POST" action="/bakiye">
                    <label>Adres</label>
                    <input type="text" name="adres" placeholder="Ali">
                    <button class="btn btn-purple">🔍 Sorgula</button>
                </form>
                {% if bakiye is not none %}
                <div style="text-align:center; margin-top:10px; padding:15px; background:#0d1117; border-radius:8px; border:1px solid #00e676;">
                    <div style="font-size:13px; color:#aaa;">{{ bakiye_adres }}</div>
                    <div style="font-size:30px; font-weight:bold; color:#00e676;">{{ bakiye }} VC</div>
                    <div style="font-size:12px; color:#aaa;">≈ ${{ (bakiye * son_fiyat)|round(2) }}</div>
                </div>
                {% endif %}
            </div>
        </div>
    </div>

    <script>
        // Fiyat grafiği
        const fiyatlar = {{ fiyatlar | tojson }};
        new Chart(document.getElementById("fiyatGrafik"), {
            type: "line",
            data: {
                labels: fiyatlar.map((_, i) => i + 1),
                datasets: [{
                    data: fiyatlar,
                    borderColor: "#00e676",
                    backgroundColor: "rgba(0,230,118,0.1)",
                    fill: true,
                    tension: 0.4,
                    pointRadius: 2
                }]
            },
            options: {
                plugins: { legend: { display: false } },
                scales: {
                    x: { ticks: { color: "#888" }, grid: { color: "#1a2035" } },
                    y: { ticks: { color: "#888" }, grid: { color: "#1a2035" } }
                }
            }
        });

        // Canlı akış güncelle
        setInterval(() => {
            fetch("/api/akis").then(r => r.json()).then(data => {
                document.getElementById("akis").innerHTML = data.map(a =>
                    `<div class="akis-item"><span>${a.mesaj}</span><span class="akis-zaman">${a.zaman}</span></div>`
                ).join("");
            });
        }, 3000);
    </script>
</body>
</html>
"""

NFT_HTML = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Van Coin NFT</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: Arial; background: #0a0e1a; color: white; }
        .header { background: linear-gradient(135deg, #1a237e, #4a148c); padding: 20px 40px; display: flex; justify-content: space-between; }
        .header h1 { font-size: 22px; }
        .nav a { color: white; text-decoration: none; background: rgba(255,255,255,0.15); padding: 8px 14px; border-radius: 6px; font-size: 13px; margin-left: 8px; }
        .container { max-width: 1100px; margin: 25px auto; padding: 0 20px; }
        .card { background: #1a1f35; border-radius: 10px; padding: 20px; border: 1px solid #2a2f45; margin-bottom: 20px; }
        .card h2 { color: #ff9100; margin-bottom: 15px; }
        input, textarea { width: 100%; padding: 10px; background: #0d1117; border: 1px solid #2a2f45; border-radius: 6px; color: white; font-size: 14px; margin-top: 5px; margin-bottom: 10px; }
        label { font-size: 13px; color: #aaa; }
        .btn { padding: 11px 20px; border: none; border-radius: 6px; cursor: pointer; font-size: 14px; width: 100%; font-weight: bold; background: #ff9100; color: #000; }
        .nft-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px; }
        .nft-kart { background: #0d1117; border: 1px solid #ff9100; border-radius: 10px; padding: 15px; }
        .nft-gorsel { width: 100%; height: 120px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-size: 48px; margin-bottom: 10px; }
        .nft-id { font-family: monospace; font-size: 11px; color: #ff9100; }
        .nft-fiyat { color: #00e676; font-weight: bold; margin-top: 5px; }
        .bos { text-align: center; color: #888; padding: 40px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🎨 Van Coin NFT Marketi</h1>
        <div>
            <a href="/" class="nav">🏠 Ana</a>
            <a href="/zincir" class="nav">⛓️ Zincir</a>
            <a href="/cuzdanlar" class="nav">💼 Cüzdan</a>
        </div>
    </div>
    <div class="container">
        <div class="card">
            <h2>🎨 NFT Mint Et</h2>
            <form method="POST" action="/nft_mint">
                <label>Sahibi (adresin)</label>
                <input type="text" name="sahip" placeholder="Ali veya cüzdan adresi" required>
                <label>NFT Adı</label>
                <input type="text" name="isim" placeholder="Van Gölü #1" required>
                <label>Açıklama</label>
                <textarea name="aciklama" placeholder="NFT hakkında açıklama..." rows="2" style="resize:none;"></textarea>
                <button class="btn">🎨 NFT Mint Et (1 VC ücret)</button>
            </form>
        </div>

        <div class="card">
            <h2>🖼️ NFT Koleksiyonu ({{ nftler|length }} adet)</h2>
            {% if nftler %}
            <div class="nft-grid">
                {% for nft in nftler %}
                <div class="nft-kart">
                    <div class="nft-gorsel" style="background: linear-gradient(135deg, #1a237e, #4a148c);">
                        🎨
                    </div>
                    <div style="font-weight:bold;">{{ nft.isim }}</div>
                    <div class="nft-id">{{ nft.id }}</div>
                    <div style="font-size:12px; color:#aaa; margin-top:4px;">{{ nft.aciklama }}</div>
                    <div style="font-size:12px; color:#888; margin-top:4px;">Sahip: {{ nft.sahip }}</div>
                    <div class="nft-fiyat">{{ nft.fiyat }} VC</div>
                    <div style="font-size:11px; color:#555;">{{ nft.zaman }}</div>
                </div>
                {% endfor %}
            </div>
            {% else %}
            <div class="bos">Henüz NFT yok. İlk NFT'yi mint et!</div>
            {% endif %}
        </div>
    </div>
</body>
</html>
"""

CUZDAN_HTML = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Cüzdanlar</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: Arial; background: #0a0e1a; color: white; }
        .header { background: linear-gradient(135deg, #1a237e, #4a148c); padding: 20px 40px; display: flex; justify-content: space-between; }
        .header h1 { font-size: 22px; }
        .nav a { color: white; text-decoration: none; background: rgba(255,255,255,0.15); padding: 8px 14px; border-radius: 6px; font-size: 13px; margin-left: 8px; }
        .container { max-width: 1100px; margin: 25px auto; padding: 0 20px; }
        .grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
        .card { background: #1a1f35; border-radius: 10px; padding: 20px; border: 1px solid #2a2f45; margin-bottom: 20px; }
        .card h2 { color: #4fc3f7; margin-bottom: 15px; }
        input { width: 100%; padding: 10px; background: #0d1117; border: 1px solid #2a2f45; border-radius: 6px; color: white; font-size: 14px; margin-top: 5px; margin-bottom: 10px; }
        label { font-size: 13px; color: #aaa; }
        .btn { padding: 11px 20px; border: none; border-radius: 6px; cursor: pointer; font-size: 14px; width: 100%; font-weight: bold; }
        .btn-blue { background: #4fc3f7; color: #000; }
        .cuzdan-kart { background: #0d1117; border: 1px solid #4fc3f744; border-radius: 8px; padding: 15px; margin: 8px 0; }
        .adres { font-family: monospace; font-size: 12px; color: #4fc3f7; word-break: break-all; }
        .yeni-cuzdan { background: #0d1117; border: 2px solid #00e676; border-radius: 10px; padding: 20px; margin-top: 15px; text-align: center; }
        .bos { text-align: center; color: #888; padding: 30px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>💼 Cüzdan Yönetimi</h1>
        <div>
            <a href="/" class="nav">🏠 Ana</a>
            <a href="/nftler" class="nav">🎨 NFT</a>
            <a href="/zincir" class="nav">⛓️ Zincir</a>
        </div>
    </div>
    <div class="container">
        <div class="grid2">
            <div class="card">
                <h2>➕ Yeni Cüzdan Oluştur</h2>
                <form method="POST" action="/cuzdan_olustur">
                    <label>İsim</label>
                    <input type="text" name="isim" placeholder="Ali" required>
                    <label>Şifre</label>
                    <input type="password" name="sifre" placeholder="Güçlü şifre" required>
                    <button class="btn btn-blue">💼 Cüzdan Oluştur</button>
                </form>
                {% if yeni_adres %}
                <div class="yeni-cuzdan">
                    <div style="color:#00e676; font-weight:bold; margin-bottom:8px;">✅ Cüzdan Oluşturuldu!</div>
                    <div style="font-size:12px; color:#aaa;">Adresin (kaydet!):</div>
                    <div class="adres" style="margin-top:5px;">{{ yeni_adres }}</div>
                </div>
                {% endif %}
            </div>

            <div class="card">
                <h2>🔐 Cüzdan Doğrula</h2>
                <form method="POST" action="/cuzdan_dogrula">
                    <label>Cüzdan Adresi</label>
                    <input type="text" name="adres" placeholder="VC...">
                    <label>Şifre</label>
                    <input type="password" name="sifre" placeholder="Şifren">
                    <button class="btn btn-blue">🔐 Doğrula</button>
                </form>
                {% if dogrulama is not none %}
                <div style="margin-top:15px; padding:12px; border-radius:8px; text-align:center;
                    background:{{ '#00e67622' if dogrulama else '#ff525222' }};
                    border:1px solid {{ '#00e676' if dogrulama else '#ff5252' }}">
                    {{ '✅ Cüzdan doğrulandı!' if dogrulama else '❌ Hatalı şifre!' }}
                </div>
                {% endif %}
            </div>
        </div>

        <div class="card">
            <h2>💼 Tüm Cüzdanlar ({{ cuzdanlar|length }})</h2>
            {% if cuzdanlar %}
                {% for adres, bilgi in cuzdanlar.items() %}
                <div class="cuzdan-kart">
                    <div style="font-weight:bold; color:#4fc3f7;">{{ bilgi.isim }}</div>
                    <div class="adres">{{ adres }}</div>
                    <div style="font-size:11px; color:#555; margin-top:4px;">Oluşturma: {{ bilgi.olusturma }}</div>
                </div>
                {% endfor %}
            {% else %}
                <div class="bos">Henüz cüzdan yok.</div>
            {% endif %}
        </div>
    </div>
</body>
</html>
"""

ZINCIR_HTML = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Blockchain Zinciri</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: Arial; background: #0a0e1a; color: white; }
        .header { background: linear-gradient(135deg, #1a237e, #4a148c); padding: 20px 40px; display: flex; justify-content: space-between; }
        .header h1 { font-size: 22px; }
        .nav a { color: white; text-decoration: none; background: rgba(255,255,255,0.15); padding: 8px 14px; border-radius: 6px; font-size: 13px; margin-left: 8px; }
        .container { max-width: 900px; margin: 25px auto; padding: 0 20px; }
        .blok { background: #1a1f35; border: 1px solid #7c4dff44; border-radius: 10px; padding: 18px; margin: 10px 0; }
        .blok-no { background: #7c4dff; color: white; padding: 4px 12px; border-radius: 20px; font-size: 13px; font-weight: bold; display: inline-block; margin-bottom: 10px; }
        .hash { font-family: monospace; font-size: 11px; color: #4fc3f7; word-break: break-all; background: #050a14; padding: 7px; border-radius: 4px; margin: 4px 0; }
        .islem { background: #0d1117; padding: 7px 12px; border-radius: 4px; margin: 3px 0; font-size: 13px; border-left: 3px solid #00e676; }
        .islem.sistem { border-left-color: #7c4dff; }
        .zincir-ok { text-align: center; color: #7c4dff; font-size: 20px; padding: 5px; }
        .gecerli { color: #00e676; }
    </style>
</head>
<body>
    <div class="header">
        <h1>⛓️ Blockchain Zinciri — <span class="gecerli">{{ 'GEÇERLİ ✓' if gecerli else 'GEÇERSİZ ✗' }}</span></h1>
        <div>
            <a href="/" class="nav">🏠 Ana</a>
            <a href="/nftler" class="nav">🎨 NFT</a>
            <a href="/cuzdanlar" class="nav">💼 Cüzdan</a>
        </div>
    </div>
    <div class="container">
        {% for blok in zincir %}
        <div class="blok">
            <span class="blok-no">Blok #{{ blok.index }}</span>
            <span style="font-size:12px; color:#888; margin-left:10px;">{{ blok.zaman_str }} | Nonce: {{ blok.nonce }}</span>
            <div class="hash">Hash: {{ blok.hash }}</div>
            <div class="hash" style="color:#555;">Önceki: {{ blok.onceki_hash }}</div>
            {% for islem in blok.islemler %}
            <div class="islem {{ 'sistem' if islem.gonderen == 'SISTEM' else '' }}">
                {% if islem.gonderen == 'SISTEM' %}🎁{% else %}💸{% endif %}
                {{ islem.gonderen }} → {{ islem.alici }}: <strong>{{ islem.miktar }} VC</strong>
                <span style="font-size:11px; color:#555;">{{ islem.zaman }}</span>
            </div>
            {% endfor %}
        </div>
        {% if not loop.last %}<div class="zincir-ok">↓</div>{% endif %}
        {% endfor %}
    </div>
</body>
</html>
"""

def zincir_verisi():
    sonuc = []
    toplam = 0
    for blok in van_coin.zincir:
        islemler = blok.veri if isinstance(blok.veri, list) else []
        toplam += len(islemler)
        sonuc.append({
            "index": blok.index, "hash": blok.hash,
            "onceki_hash": blok.onceki_hash, "nonce": blok.nonce,
            "zaman_str": time.strftime("%d/%m/%Y %H:%M", time.localtime(blok.zaman)),
            "islemler": islemler
        })
    return sonuc, toplam

@app.route("/")
def anasayfa():
    _, toplam = zincir_verisi()
    return render_template_string(HTML,
        blok_sayisi=len(van_coin.zincir), islem_sayisi=toplam,
        bekleyen=len(van_coin.bekleyen_islemler),
        son_fiyat=van_coin.fiyat_gecmisi[-1],
        fiyatlar=van_coin.fiyat_gecmisi,
        nft_sayisi=len(van_coin.nftler),
        akis=van_coin.canli_akis,
        zorluk=van_coin.zorluk, odul=van_coin.odul,
        bakiye=None, bakiye_adres=None)

@app.route("/islem", methods=["POST"])
def islem():
    van_coin.islem_ekle(request.form["gonderen"], request.form["alici"], float(request.form["miktar"]))
    return redirect("/")

@app.route("/madencilik", methods=["POST"])
def madencilik():
    van_coin.madencilik_yap(request.form["madenci"])
    return redirect("/")

@app.route("/bakiye", methods=["POST"])
def bakiye():
    adres = request.form["adres"]
    b = van_coin.bakiye_hesapla(adres)
    _, toplam = zincir_verisi()
    return render_template_string(HTML,
        blok_sayisi=len(van_coin.zincir), islem_sayisi=toplam,
        bekleyen=len(van_coin.bekleyen_islemler),
        son_fiyat=van_coin.fiyat_gecmisi[-1],
        fiyatlar=van_coin.fiyat_gecmisi,
        nft_sayisi=len(van_coin.nftler),
        akis=van_coin.canli_akis,
        zorluk=van_coin.zorluk, odul=van_coin.odul,
        bakiye=b, bakiye_adres=adres)

@app.route("/nftler")
def nftler():
    return render_template_string(NFT_HTML, nftler=list(reversed(van_coin.nftler)))

@app.route("/nft_mint", methods=["POST"])
def nft_mint():
    van_coin.nft_mint(request.form["sahip"], request.form["isim"], request.form.get("aciklama", ""))
    return redirect("/nftler")

@app.route("/cuzdanlar")
def cuzdanlar():
    return render_template_string(CUZDAN_HTML, cuzdanlar=van_coin.cuzdanlar, yeni_adres=None, dogrulama=None)

@app.route("/cuzdan_olustur", methods=["POST"])
def cuzdan_olustur():
    adres = van_coin.cuzdan_olustur(request.form["isim"], request.form["sifre"])
    return render_template_string(CUZDAN_HTML, cuzdanlar=van_coin.cuzdanlar, yeni_adres=adres, dogrulama=None)

@app.route("/cuzdan_dogrula", methods=["POST"])
def cuzdan_dogrula():
    sonuc = van_coin.cuzdan_dogrula(request.form["adres"], request.form["sifre"])
    return render_template_string(CUZDAN_HTML, cuzdanlar=van_coin.cuzdanlar, yeni_adres=None, dogrulama=sonuc)

@app.route("/zincir")
def zincir():
    z, _ = zincir_verisi()
    return render_template_string(ZINCIR_HTML, zincir=z, gecerli=van_coin.zincir_gecerli_mi())

@app.route("/api/akis")
def api_akis():
    return jsonify(van_coin.canli_akis)

if __name__ == "__main__":
    app.run(debug=True)