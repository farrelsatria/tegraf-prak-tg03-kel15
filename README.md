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
|-- img/                    # folder image untuk dokumentasi
|-- src/                    # folder source code
|-- TG03-Traversal.pptx     # file pptx materi traversal
|-- README.md               # file markdown penjelasan repository
```

## C. Cara Menjalankan Program



## D. Tabel Hasil Uji