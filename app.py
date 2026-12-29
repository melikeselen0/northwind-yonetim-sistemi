from flask import Flask, render_template_string, request
import sqlite3

app = Flask(__name__)

def veritabani():
    conn = sqlite3.connect("northwind.db")
    conn.row_factory = sqlite3.Row
    return conn

HTML = """
<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<title>Northwind Yönetim Sistemi</title>
<style>
body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: #f1f4f9;
    color: #243247;
}
header {
    background: #172b4d;
    color: white;
    padding: 25px;
}
header h1 { margin: 0; }
nav {
    background: #243b60;
    padding: 15px;
}
nav a {
    color: white;
    text-decoration: none;
    margin-right: 25px;
}
.container {
    padding: 30px;
}
.cards {
    display: flex;
    gap: 20px;
    flex-wrap: wrap;
}
.card {
    background: white;
    padding: 25px;
    border-radius: 12px;
    flex: 1;
    min-width: 160px;
    box-shadow: 0 2px 8px #ddd;
}
.card h2 { color: #2874c6; }
input {
    padding: 12px;
    width: 250px;
    border: 1px solid #ccc;
    border-radius: 6px;
}
button {
    padding: 12px 20px;
    background: #2874c6;
    color: white;
    border: none;
    border-radius: 6px;
    cursor: pointer;
}
table {
    width: 100%;
    border-collapse: collapse;
    background: white;
    margin-top: 20px;
}
th, td {
    padding: 12px;
    border-bottom: 1px solid #ddd;
    text-align: left;
}
th {
    background: #243b60;
    color: white;
}
tr:hover { background: #edf4fc; }
footer {
    padding: 20px;
    text-align: center;
    color: #777;
}
</style>
</head>
<body>

<header>
<h1>Northwind Yönetim Sistemi</h1>
<p>Veritabanı Yönetim ve Takip Paneli</p>
</header>

<nav>
<a href="/">Ana Sayfa</a>
<a href="/Customers">Müşteriler</a>
<a href="/Products">Ürünler</a>
<a href="/Orders">Siparişler</a>
</nav>

<div class="container">
<h2>{{ baslik }}</h2>
{{ icerik|safe }}
</div>

<footer>Northwind Yönetim Sistemi | 2026</footer>
</body>
</html>
"""

@app.route("/")
def ana_sayfa():
    conn = veritabani()
    tablolar = ["Customers", "Products", "Orders"]
    sayilar = {}

    for tablo in tablolar:
        try:
            sayilar[tablo] = conn.execute(
                f'SELECT COUNT(*) FROM "{tablo}"'
            ).fetchone()[0]
        except sqlite3.Error:
            sayilar[tablo] = 0

    conn.close()

    icerik = "<div class='cards'>"
    for tablo, sayi in sayilar.items():
        icerik += f"""
        <div class='card'>
        <h3>{tablo}</h3>
        <h2>{sayi}</h2>
        <p>Toplam kayıt</p>
        </div>
        """
    icerik += "</div>"
    icerik += "<p>Northwind veritabanınıza hoş geldiniz.</p>"

    return render_template_string(
        HTML, baslik="Genel Bakış", icerik=icerik
    )

@app.route("/<tablo>")
def listele(tablo):
    tablolar = {
        "Customers": "Müşteriler",
        "Products": "Ürünler",
        "Orders": "Siparişler"
    }

    if tablo not in tablolar:
        return "Sayfa bulunamadı", 404

    arama = request.args.get("q", "")
    conn = veritabani()

    try:
        kolonlar = conn.execute(
            f'PRAGMA table_info("{tablo}")'
        ).fetchall()

        if arama:
            kosullar = " OR ".join(
                f'CAST("{kolon["name"]}" AS TEXT) LIKE ?'
                for kolon in kolonlar
            )
            sorgu = f'SELECT * FROM "{tablo}" WHERE {kosullar} LIMIT 100'
            veriler = conn.execute(
                sorgu, [f"%{arama}%"] * len(kolonlar)
            ).fetchall()
        else:
            veriler = conn.execute(
                f'SELECT * FROM "{tablo}" LIMIT 100'
            ).fetchall()

        conn.close()

        icerik = """
        <form method="GET">
        <input name="q" placeholder="Arama yap..." value="{}">
        <button type="submit">Ara</button>
        </form>
        """.format(arama)

        if kolonlar:
            icerik += "<table><tr>"
            for kolon in kolonlar:
                icerik += f"<th>{kolon['name']}</th>"
            icerik += "</tr>"

            for satir in veriler:
                icerik += "<tr>"
                for kolon in kolonlar:
                    deger = satir[kolon["name"]]
                    icerik += f"<td>{deger if deger is not None else ''}</td>"
                icerik += "</tr>"

            icerik += "</table>"
        else:
            icerik += "<p>Bu tabloda sütun bulunamadı.</p>"

        return render_template_string(
            HTML, baslik=tablolar[tablo], icerik=icerik
        )

    except sqlite3.Error as hata:
        conn.close()
        return f"Veritabanı hatası: {hata}"

if __name__ == "__main__":
    app.run(debug=True)