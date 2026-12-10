# Praktikum TG03 Kelompok 15

| | |
| :--- | :--- |
| **Tugas** | Praktikum TG03 (The Knight's Tour) |
| **Kelas** | Teori Graf (A) |
| **Anggota Kelompok** | *5025251152* Dewa Ngakan Putu Sunyananda Triyanca <br> *5025251138* Farrel Satria Mukti <br> *5025251178* Fazli Irham Ramadhan Abdillah |

## A. Penjelasan Permasalahan (The Knight's Tour)

The Knight's Tour adalah permasalahan menggerakkan sebuah bidak kuda pada papan catur 8 x 8 sehingga kuda mengunjungi seluruh 64 kotak tepat satu kali, dengan hanya memakai gerakan kuda (berbentuk huruf L: dua kotak lurus lalu satu kotak menyamping).

![](/img/the-knights-tour.jpeg)

### Model Graf

Permasalahan ini dapat dimodelkan sebagai graf (knight's graph):
* **Vertex**: setiap kotak papan (64 vertex).
* **Edge**: menghubungkan dua kotak yang dapat dicapai satu sama lain dengan satu langkah kuda.

Dengan model tersebut, Knight's Tour adalah pencarian Hamilton path atau Hamilton cycle pada knight's graph.

### Jenis Tour

| Jenis | Konsep graf | Syarat |
| - | - | - |
| **Open tour** | Hamilton path | Seluruh 64 kotak dikunjungi tepat sekali, tour boleh berakhir di sebarang kotak. |
| **Closed tour** | Hamilton cycle | Seluruh 64 kotak dikunjungi tepat sekali, dan kotak terakhir adalah attacking square dari kotak awal (kuda dapat melompat dari kotak terakhir ke kotak awal dalam satu langkah). |

* Pada closed tour, kotak awal dapat dipilih sebarang karena sebuah siklus dapat diputar untuk dimulai dari kotak mana pun.
* Closed tour hanya mungkin jika jumlah kotak genap, karena kuda selalu berpindah warna kotak. Papan 8 x 8 (64 kotak) memenuhi syarat ini.

### Tujuan Program

Maka dari itu, akan dibuat sebubah program yang menerima kotak awal dari pengguna, lalu menampilkan rute open tour atau closed tour pada papan 8 x 8 secara visual (nomor langkah dan garis rute).

## B. Penyelesaian (Program)

Program memakai **backtracking dengan heuristik Warnsdorff**. Pencarian dimulai dengan menempatkan kuda pada kotak awal yang dipilih pengguna dan menandai kotak tersebut sebagai sudah dikunjungi. Dari posisi kuda saat ini, program membuat daftar lompatan yang sah, yaitu lompatan berbentuk huruf L yang tujuannya masih berada di dalam papan dan belum pernah dikunjungi.
 
Daftar lompatan tersebut tidak dicoba sembarang urutan, melainkan diurutkan dengan **aturan Warnsdorff**, lompatan menuju kotak yang memiliki jumlah lompatan lanjutan paling sedikit dicoba lebih dulu. Kotak yang sulit dijangkau, seperti kotak di tepi dan sudut papan, dikunjungi lebih awal sebelum jalan masuknya tertutup oleh kotak lain, sehingga peluang kuda terjebak berkurang. Jika dua atau lebih lompatan memiliki jumlah lompatan lanjutan yang sama (tie-break), urutannya diacak. Pengacakan ini membuat setiap percobaan menelusuri jalur yang berbeda, yang diperlukan oleh mekanisme retry di bawah.
 
Lompatan dicoba sesuai urutan tersebut secara rekursif. Jika kuda buntu sebelum seluruh 64 kotak terkunjungi, program melakukan **backtrack**, yaitu membatalkan langkah terakhir, membuka kembali tanda kunjungan kotak tersebut, lalu mencoba lompatan lain dari kotak sebelumnya. Karena kuda hampir tidak pernah buntu pada papan 8 x 8 saat Warnsdorff dipakai, backtracking di sini berfungsi sebagai  pengaman yang menjamin hasil akhir tetap benar.
 
Ketika 64 kotak sudah terkunjungi, tour diperiksa menurut mode yang dipilih. Pada **open tour**, tour langsung diterima karena boleh berakhir di sebarang kotak. Pada **closed tour**, tour hanya diterima jika kotak terakhir merupakan *attacking square* dari kotak awal. Jika tidak, tour dianggap buntu dan program melakukan backtrack untuk mencari jalur lain. Syarat ini membuat closed tour lebih sulit ditemukan daripada open tour.
 
Karena backtracking pada kasus buruk bersifat eksponensial, program memakai **batas backtrack**, yaitu jumlah maksimum langkah mundur yang diizinkan dalam satu percobaan. Jika batas ini terlampaui, percobaan dihentikan dan program melakukan **retry**, pencarian diulang dari kotak awal yang sama dengan urutan tie-break acak yang baru, sehingga jalur pencarian berbeda dan tidak terjebak pada cabang yang buruk. Percobaan diulang sampai tour yang memenuhi syarat ditemukan. Nilai batas backtrack diatur sebagai konstanta pada program.
 
Setelah tour ditemukan, hasilnya diverifikasi sebelum ditampilkan, seluruh 64 kotak harus unik, setiap perpindahan harus berupa lompatan kuda yang sah, dan untuk closed tour langkah ke-64 harus menyerang langkah ke-1. Jumlah backtrack dan waktu komputasi dicatat dan ditampilkan sebagai statistik.

### Struktur Repositori

```
tegraf-prak-tg03-kel15/
|-- .gitignore              # aturan file yang tidak perlu dilacak Git
|-- img/                    # gambar untuk dokumentasi
|-- src/                    # source code program
|   |-- board.py            # konstanta papan, koordinat, notasi, dan gerakan kuda
|   |-- verifier.py         # validasi rute open tour dan closed tour
|   |-- solver.py           # pencarian rute dengan backtracking dan Warnsdorff
|   |-- gui.py              # antarmuka Tkinter dan animasi rute
|   `-- main.py             # entry point untuk menjalankan aplikasi
|-- TG03-Traversal.pptx     # materi presentasi traversal
`-- README.md               # dokumentasi proyek dan cara kerja program
```

## C. Cara Menjalankan Program

Ikuti langkah-langkah berikut untuk menjalankan program python penyelesaian permasalahan "The Knight's Tour".

1. Prasyarat
    * Python versi 3.10 atau lebih terbaru
    * Tkinter (umumnya sudah termasuk pada instalasi Python standar). Cek dengan:
        ```bash
        python3 -m tkinter
        ```
    * Jika perintah pengecekan gagal, install Tkinter sesuai sistem operasi dan distribusi Python yang digunakan:
        * Debian/Ubuntu:
            ```bash
            sudo apt update
            sudo apt install python3-tk
            ```
        * macOS dengan Homebrew: versi paket Tkinter harus sesuai dengan versi minor Python. Contoh untuk Python 3.14:
            ```bash
            brew install python@3.14 python-tk@3.14
            ```
            Jika Python dari Homebrew sudah terpasang, cukup instal paket Tkinter yang sesuai, misalnya `brew install python-tk@3.14`. Ganti `3.14` dengan versi Python yang digunakan.
        * Windows: jalankan kembali installer Python, pilih **Modify**, lalu pastikan komponen **Tcl/Tk and IDLE** terpilih.
        * Distribusi Linux lain: instal paket Tkinter melalui package manager distribusi tersebut. Nama paket dapat berbeda; pastikan paketnya sesuai dengan versi Python yang digunakan.
    * Setelah instalasi, cek kembali dengan `python3 -m tkinter`. Jika menggunakan virtual environment, pastikan environment dibuat dengan interpreter Python yang sama.
2. Clone repository ini dan masuk ke direktori source code
   ```bash
   git clone https://github.com/farrelsatria/tegraf-prak-tg03-kel15.git
   cd tegraf-prak-tg03-kel15/src/
   ```
3. Persiapkan venv (opsional)
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
4. Jalankan program
   ```bash
   # tanpa venv
   python3 main.py
   ```
   ```bash
   # dengan venv
   python main.py
   ```
5. Klik salah satu kotak untuk memulai program. Panel di sisi kanan digunakan untuk memilih mode, algoritma, kecepatan rute, dan melihat hasil statistik dari program.

## D. Tabel Hasil Uji (Start dari A1)

|Mode|Algoritma|Hasil|
|-|-|-|
|Open Tour|Warnsdorff + Backtracking|![](/img/open-1.jpeg)|
|Open Tour|Backtracking|![](/img/open-2.jpeg)|
|Closed Tour|Warnsdorff + Backtracking|![](/img/closed-1.jpeg)|
|Closed Tour|Backtracking|![](/img/closed-2.jpeg)|

Pada backtracking biasa, langkah dicoba berdasarkan urutan tetap tanpa heuristik Warnsdorff untuk memprioritaskan kotak yang memiliki pilihan langkah paling sedikit. Akibatnya, pencarian dapat menjelajahi sangat banyak kemungkinan. Pada program ini, pencarian dihentikan setelah mencapai batas 500.000 backtrack dan hanya dilakukan satu kali percobaan. Karena itu, hasil “tidak ditemukan” berarti pencarian berhenti sebelum menemukan rute, bukan berarti rute tersebut tidak ada. Pada closed tour, syarat tambahan bahwa kotak terakhir harus terhubung ke kotak awal membuat pencariannya lebih ketat.