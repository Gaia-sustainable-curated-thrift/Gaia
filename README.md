# Gaia

**Gaia** adalah platform marketplace thrifting untuk membeli dan menjual pakaian bekas layak pakai. Melalui konsep **circular fashion**, Gaia ingin memberikan pakaian kesempatan kedua sekaligus mengurangi limbah *fast fashion*.

| Informasi | Keterangan |
| --- | --- |
| **Aplikasi (deployed)** | https://danar-iqbal-gaia.pws.cs.ui.ac.id |
| **Desain** | [Gaia di Figma](https://www.figma.com/design/gTTsLkfL1qaaPdEomnRfKf/Gaia?node-id=1-4&t=S3z03qUIKvsz1lNL-1) |
| **Deployment** | PWS, otomatis lewat GitHub Actions setelah semua test lulus |

## Daftar Isi

- [Fokus MVP](#fokus-pengembangan-mvp) dan [pembagian modul](#cakupan-mvp-dan-pembagian-modul)
- Modul: [User](#modul-user--authentication-danar), [Product](#modul-product-kayla), [Chat](#modul-chat-deva), [Transaksi](#modul-transaksi-salma), [Review & Rating](#modul-review--rating-keisha)
- [API dan integrasi](#api-dan-integrasi-mvp)
- [Menjalankan proyek lokal](#menjalankan-proyek-secara-lokal)
- [Pengujian](#pengujian)
- [Deployment PWS](#auto-deploy-ke-pws) dan [keamanan](#keamanan-dan-konfigurasi-deployment)
- [Pengembangan setelah MVP](#pengembangan-setelah-mvp)
- [AI disclosure](#pernyataan-penggunaan-ai-ai-disclosure)

## Fokus Pengembangan: MVP

**Saat ini, tim Gaia sedang mengembangkan Minimum Viable Product (MVP) yang terdiri dari lima modul utama: User, Product, Chat, Transaksi, serta Review & Rating.** Pengembangan tahap ini memprioritaskan penyelesaian dan integrasi kelima modul agar alur dasar marketplace dapat digunakan dari pendaftaran akun hingga pemberian review setelah transaksi.

Pembagian tanggung jawab MVP adalah **Danar: User, Kayla: Product, Deva: Chat, Salma: Transaksi, dan Keisha: Review & Rating**. Cakupan tiap modul dijelaskan pada bagian pembagian modul di bawah.

**Fitur selain kelima modul tersebut berada di luar cakupan pengembangan MVP.** Pengembangan fitur tambahan baru dilakukan setelah seluruh modul MVP selesai dikembangkan, terintegrasi, diuji, dan berjalan dengan baik. Fitur tambahan yang sudah terdapat pada kode tetap dapat dipertahankan, tetapi bukan prioritas penyelesaian tahap MVP.

## Anggota Kelompok

| No. | Nama                | NPM          |
| --: | ------------------- | ------------ |
|   1 | **Danar Iqbal Abi Zaidan Suharso** | `2506534371` |
|   2 | **I Gede Devadatta A.D**            | `2506622481` |
|   3 | **Keisha Janice Maulina Napitupulu**          | `2506551232` |
|   4 | **Kayla Kirana Ali Trimardhany**           | `2506603854` |
|   5 | **Salma Maharani**           | `2506586532` |

## Cakupan MVP dan Pembagian Modul

| No. | Penanggung jawab | Modul | Target pengembangan MVP |
| --: | ---------------- | ----- | ----------------------- |
| 1 | **Danar** | **User / Authentication** | Registrasi, login/logout, profil dan foto profil, keamanan serta penghapusan akun, dan wishlist produk favorit. |
| 2 | **Kayla** | **Product / Listing** | Pengelolaan listing, foto produk, kategori, harga, kondisi, status ketersediaan, detail produk, serta pencarian/filter dasar untuk menemukan produk. |
| 3 | **Deva** | **Chat / Messaging** | Percakapan dan pesan antara buyer dan seller untuk membahas produk serta transaksi. |
| 4 | **Salma** | **Transaksi** | Keranjang, checkout, pembuatan pesanan, alur pembayaran, serta pelacakan status transaksi. |
| 5 | **Keisha** | **Review & Rating** | Pemberian dan penampilan review/rating setelah transaksi, dengan pembatasan berdasarkan pihak yang bertransaksi. |

Pencarian/filter dasar menjadi bagian pendukung Product, dan keranjang menjadi bagian Transaksi. Keduanya tidak memiliki penanggung jawab modul terpisah. Wishlist dasar menjadi bagian modul User. Halaman My Products (Produk Saya) di area akun menampilkan listing milik pengguna dan menghubungkan aksi jual, edit, serta hapus dari modul Product. Semua pengguna terdaftar dapat menjadi seller tanpa pendaftaran peran tambahan. Kelima modul dikembangkan dengan pembatasan akses sesuai peran dan kepemilikan data.

## User Roles dalam MVP

| Role | Peran dan target hak akses |
| ---- | ------------------------- |
| **Guest** | Melihat katalog, mencari produk, dan melihat detail produk; registrasi/login untuk menggunakan fitur akun. |
| **Registered User** | Dapat berperan sebagai buyer dan seller: mengelola profil/listing sendiri, menyimpan produk ke wishlist, berkomunikasi, bertransaksi, serta memberikan review/rating sesuai ketentuan transaksi. |
| **Admin** | Mengelola data melalui Django admin dan memverifikasi pembayaran/pengiriman melalui Manage Orders. Dashboard dan moderasi lanjutan bukan bagian target MVP saat ini. |

## Tampilan Aplikasi

| Beranda (desktop) | Beranda (mobile) |
| :---: | :---: |
| ![Beranda desktop](docs/screenshots/home-desktop.jpg) | ![Beranda mobile](docs/screenshots/home-mobile.jpg) |

| Halaman listing | Search dengan filter |
| :---: | :---: |
| ![Listing](docs/screenshots/listing.jpg) | ![Search dan filter](docs/screenshots/search-filter.jpg) |

| Detail produk (pembeli) | Shopping bag |
| :---: | :---: |
| ![Detail produk](docs/screenshots/product-detail.jpg) | ![Shopping bag](docs/screenshots/bag-drawer.jpg) |

| Detail produk (pemilik listing) | Form jual / edit |
| :---: | :---: |
| ![Detail untuk pemilik](docs/screenshots/product-owner.jpg) | ![Form jual](docs/screenshots/sell-form.jpg) |

| Card produk milik sendiri di mobile |
| :---: |
| ![Card pemilik di mobile](docs/screenshots/cards-owner-mobile.jpg) |

## Sumber Data (Dataset)

Katalog Gaia tidak diambil dari dataset publik atau API katalog eksternal. Data pengembangan berasal dari listing yang dibuat tim dan fixture demo:

- **Katalog dasar:** `seed_products` menambahkan 4 produk contoh dan 10 kategori (Women/Men beserta Tops, Bottoms, Shoes, dan Bags).
- **Katalog thrift tambahan:** `seed_thrift_catalog` menambahkan 10 listing sintetis dengan aset ilustrasi yang sudah ada di repository. Command dapat diulang tanpa menggandakan listing yang sama untuk seller yang sama.
- **Akun:** dibuat melalui registrasi atau login Google. `seed_account_demo` menambahkan snapshot order dan wishlist ke akun demo yang sudah ada; command ini tidak membuat kredensial akun.
- **Review demo:** `seed_reviews` membuat review sintetis untuk kebutuhan pengujian tampilan.

Data demo bukan penawaran barang, pembayaran, transaksi, atau review nyata. Google OAuth dan Cloudinary merupakan integrasi autentikasi/penyimpanan, bukan sumber dataset katalog.

## Modul User / Authentication (Danar)

Modul User menyediakan identitas akun dan area pribadi yang digunakan bersama oleh modul Product, Chat, Transaksi, serta Review & Rating. Autentikasi menggunakan Django Authentication; Google login menggunakan `django-allauth`.

### Fitur

- **Registrasi dan autentikasi:** membuat akun dengan nama lengkap, email, dan password; login menggunakan email atau username; login Google; serta logout melalui POST dengan konfirmasi.
- **Profil:** melihat dan mengubah nama, username, nomor telepon, kota, negara, serta foto profil. Nama, username, nomor telepon, kota, dan negara wajib diisi saat menyimpan perubahan profil; foto profil opsional. Email tidak dapat diubah melalui form profil. Foto JPG/PNG/WebP dibatasi 2 MB dan dimensi 4096 piksel per sisi, lalu diproses menjadi gambar persegi 512 x 512 piksel.
- **Keamanan akun:** verifikasi email dengan tautan 24 jam dan kirim ulang dengan cooldown satu menit per akun; ganti password untuk akun dengan password lokal; serta reset password melalui email. Akun tanpa password lokal mendapat keterangan mengenai external sign-in.
- **Penghapusan akun:** konfirmasi password untuk akun lokal atau tautan email untuk akun tanpa password lokal, disertai frasa `DELETE` dan persetujuan penghapusan. Akun dengan pesanan pembelian atau penjualan yang belum selesai tidak dapat dihapus.
- **Wishlist:** melihat produk favorit, menghapus item dengan soft delete, dan mengembalikan penghapusan terakhir melalui undo. Produk berstatus sold disembunyikan dari daftar favorit yang ditampilkan.
- **Area akun:** ringkasan aktivitas, My Products dengan filter available/sold, serta daftar dan detail My Orders. My Products, My Orders, dan Wishlist menggunakan pagination 12 item per halaman.

### Hak akses dan batas integrasi

| Aksi | Guest | Pengguna login |
| ---- | ----- | -------------- |
| Registrasi, login, permintaan reset password | tersedia | registrasi/login mengarahkan ke profil |
| Melihat atau mengubah profil | diarahkan ke login | hanya akun sendiri |
| Melihat wishlist | diarahkan ke login | hanya data milik sendiri |
| Melihat pesanan | diarahkan ke login | pesanan sendiri; seller melihat daftar penjualan pada My Sales tanpa detail, kontak, atau alamat buyer; staff aktif dapat mengakses Manage Orders |
| Menghapus/mengembalikan item wishlist | tidak | hanya item sendiri, melalui POST |
| Melihat My Products | diarahkan ke login | hanya listing sendiri |
| Menghapus akun | tidak | akun sendiri setelah konfirmasi dan pemeriksaan pesanan |

View membatasi akses berdasarkan pengguna login, dan form perubahan data menggunakan CSRF. Keunikan email nonkosong dijamin pada database; username support dicadangkan untuk akun sistem. Status verifikasi email bersumber dari `allauth.account.EmailAddress`.

Halaman akun menjadi pintu masuk ke modul lain: aksi buat/edit/hapus listing ditangani Product, sedangkan checkout, pembayaran, pembatalan, dan perubahan status transaksi menjadi tanggung jawab modul Transaksi. `AccountOrder` saat ini berada di app `accounts` dan digunakan bersama oleh Transaksi, Chat, serta Review & Rating. Menampilkan order di halaman akun tidak berarti modul User memverifikasi pembayaran.

### Peta kode

| File | Isi |
| ---- | --- |
| `accounts/models.py` | profil tambahan, snapshot wishlist, dan model pesanan bersama |
| `accounts/forms.py` | form login, registrasi, edit profil/foto, dan konfirmasi hapus akun |
| `accounts/views.py`, `accounts/urls.py`, `accounts/order_display.py` | alur akun, verifikasi, wishlist, My Products, serta tampilan status My Orders |
| `accounts/adapters.py`, `accounts/identity.py` | penyesuaian allauth dan pemeriksaan username sistem |
| `accounts/avatars.py`, `accounts/signals.py` | penamaan foto dan pembersihan avatar setelah commit |
| `accounts/migrations/` | skema akun, integritas email, dan pemindahan status verifikasi lama |
| `accounts/management/commands/` | audit email duplikat dan data demo akun |
| `templates/accounts/`, `templates/registration/` | halaman akun, autentikasi, serta template email |
| `static/js/accounts.js`, `static/css/accounts.css` | interaksi dan styling area akun |
| `accounts/tests.py` | unit test dan pengujian request untuk alur akun serta pembatasan akses |

### Rute

Semua rute berikut menggunakan awalan `/accounts/`.

| URL | Fungsi |
| --- | ------ |
| `register/`, `created/`, `login/`, `logout/` | registrasi, konfirmasi akun, login, dan logout |
| `google/login/` | masuk melalui Google; callback di `google/login/callback/` |
| `verify/<token>/`, `verify/resend/` | verifikasi dan kirim ulang email |
| `profile/`, `profile/edit/`, `settings/` | profil dan pengaturan akun |
| `password/change/`, `password/reset/` | ganti password dan awal alur reset melalui email |
| `products/` | My Products |
| `orders/`, `orders/<pk>/` | daftar dan detail pesanan sendiri |
| `orders/?scope=manage` | daftar pesanan untuk staff aktif yang memverifikasi pembayaran dan pengiriman |
| `wishlist/`, `wishlist/<pk>/remove/`, `wishlist/undo/` | daftar favorit, hapus, dan undo |
| `delete/`, `delete/email/`, `delete/confirm/<token>/` | konfirmasi penghapusan akun |

## Modul Product (Kayla)

### Fitur

- **Katalog:** beranda, halaman per departemen (Women/Men), halaman "Picked For You", tab kategori yang menyaring card tanpa reload.
- **Search dan filter:** cari berdasarkan judul, deskripsi, tag, atau kategori; filter harga, gender, kategori, dan kondisi. Filter memakai **HTMX**, jadi hasil dan jumlahnya berganti tanpa reload dan URL tetap bisa dibagikan.
- **Detail produk:** galeri foto dengan zoom, info seller beserta rating dari review, dan rekomendasi "Also see".
- **CRUD listing (hanya pemilik):** buat, edit, dan hapus listing dengan validasi ketat (harga rupiah, maksimal 5 foto, ukuran dan isi gambar diperiksa). Form dikirim lewat `fetch`, error validasi muncul langsung di form. Hapus dari card langsung menghilangkan card tanpa reload. Listing yang sudah **sold** disembunyikan dari toko tetapi tetap bisa dibuka pemiliknya.
- **Shopping bag:** disimpan di session sehingga tamu juga bisa belanja. Tombol "Add to bag" dan "Save to wishlist" memakai **optimistic UI**: tampilan berubah seketika, lalu dibatalkan otomatis kalau server menolak. Ditekan lagi berarti membatalkan (undo).
- **Microinteraction:** foto produk "terbang" ke bag, ledakan hati kecil di wishlist, transisi foto dari card ke halaman detail, tab yang bergeser, drawer yang meluncur, navbar yang menyembunyikan diri saat scroll. Semua mati otomatis kalau pengguna mengaktifkan *reduce motion*.

### Hak akses dan keamanan

| Aksi | Guest | Registered User | Pemilik listing |
| ---- | :---: | :---: | :---: |
| Lihat katalog, search, detail | ya | ya | ya |
| Add to bag | ya | ya | tidak (tidak bisa beli produk sendiri) |
| Wishlist | diarahkan ke login | ya | tidak |
| Buat listing | diarahkan ke login | ya | ya |
| Edit atau hapus listing | tidak | tidak (404) | ya |
| Buka listing yang sudah sold | tidak (404) | tidak (404) | ya |

- **`@owner_required`** (`products/decorators.py`): mengambil listing dari slug URL hanya kalau milik user yang login. Selain itu 404, bukan 403, supaya listing orang lain tidak bisa ditebak.
- **`@rate_limit`** (`products/decorators.py`): membatasi jumlah POST per user (tamu per sesi). Contoh: bikin listing 10 per jam, bag 60 per menit. Kalau terlampaui, server menjawab 429 dengan header `Retry-After` dan pesan yang ditampilkan di halaman.
- Seller, slug, dan status tidak ada di form, jadi tidak bisa diubah dengan memanipulasi request. Parameter `?next=` hanya diterima kalau mengarah ke situs ini.

### Peta kode

| File | Isi |
| ---- | --- |
| `products/models.py` | `Category`, `Product`, `ProductImage` |
| `products/forms.py` | form listing, field harga rupiah, validasi foto |
| `products/views.py` | halaman toko, jual/edit/hapus, bag, wishlist (urut sesuai alur pengunjung) |
| `products/decorators.py` | `owner_required` dan `rate_limit` |
| `products/cart.py` | logika shopping bag di session |
| `products/storage.py` | memilih tempat simpan foto (lokal atau Cloudinary) |
| `templates/products/` | halaman dan potongan template (`includes/`) |
| `static/js/gaia.js` | inti JS: search navbar, bag, toast, navbar |
| `static/js/products/` | satu file JS per fitur: tabs, search, gallery, wishlist, listing-form, listing-delete, home, page-transitions |
| `products/tests.py`, `test_*.py`, `e2e.py` | unit test dan functional test Playwright |

### Rute

| URL | Fungsi |
| --- | ------ |
| `/products/`, `/products/shop/<gender>/`, `/products/picked/` | beranda dan listing; `gender` bernilai `women` atau `men` |
| `/products/search/?q=` | search dan filter |
| `/products/<slug>/` | detail produk |
| `/products/sell/`, `/products/<slug>/edit/`, `/products/<slug>/delete/` | jual, edit, hapus (login, hanya pemilik) |
| `/products/bag/add/<slug>/`, `bag/remove/<slug>/`, `bag/set/<slug>/`, `bag/undo/` | shopping bag |
| `/products/wishlist/add/<slug>/`, `wishlist/remove/<slug>/` | wishlist |

## Modul Chat (Deva)

Modul Chat menyediakan percakapan antara buyer dan seller mengenai produk, serta percakapan dengan Gaia Care untuk bantuan umum dan pertanyaan pesanan. Modul ini terhubung dengan Product melalui tombol **Chat** pada detail produk, dengan User melalui area akun, dan dengan Transaksi melalui detail pesanan. Pembaruan pesan menggunakan API JSON internal dengan polling.

### Fitur

- **Inbox:** daftar percakapan terbaru, pencarian, filter **All** dan **Belum dibaca**, jumlah pesan belum dibaca per percakapan, empty state, serta skeleton saat data dimuat.
- **Ruang chat:** kartu produk atau pesanan sebagai konteks, pemisah tanggal, balon pesan, waktu kirim, serta status **Sent** dan **Read**.
- **Jenis percakapan:** chat produk antara buyer dan seller, chat support dengan Gaia Care, dan chat pesanan antara pembeli dan Gaia Care. Percakapan yang sudah ada dipakai kembali sehingga tidak terbentuk duplikat.
- **Jenis pesan:** teks hingga 2.000 karakter, foto, penawaran harga, kartu produk, dan pesan sistem.
- **Penawaran harga:** buyer mengajukan harga pada chat produk, lalu seller dapat menerima atau menolak selama produk masih tersedia. Harga yang diterima otomatis dipakai pada bag dan checkout buyer tersebut.
- **Pintu masuk:** ikon chat dengan jumlah pesan belum dibaca pada navbar, menu navigasi, menu **Messages** di area akun, tombol **Chat** pada detail produk, **Contact** pada footer, dan **Chat Seller** serta **Tanya soal pesanan ini** pada detail pesanan.
- **Pembaruan otomatis:** ruang chat memeriksa pesan baru, status baca, dan status penawaran setiap 3 detik, sedangkan inbox diperbarui setiap 15 detik.
- **Waktu lokal:** server mengirim waktu berformat ISO, lalu browser menampilkannya sesuai zona waktu pengguna.

### Hak akses dan batas integrasi

| Aksi | Guest | Pengguna login |
| ---- | ----- | -------------- |
| Membuka inbox atau ruang chat | diarahkan ke login | hanya percakapan yang diikuti; selain itu menerima 404 |
| Memulai chat produk | diarahkan ke login | tersedia, kecuali pada produk sendiri |
| Memulai chat support | diarahkan ke login | satu percakapan untuk setiap pengguna |
| Memulai chat pesanan | diarahkan ke login | hanya pemilik pesanan |
| Mengirim pesan | tidak | hanya peserta percakapan |
| Mengajukan penawaran | tidak | hanya buyer pada chat produk yang listingnya masih tersedia |
| Menerima atau menolak penawaran | tidak | hanya seller pada percakapan tersebut |
| Membuka foto chat | tidak | hanya peserta percakapan |

Aturan pengiriman pesan dan penawaran diperiksa pada `chat/services.py`, sehingga aturan yang sama berlaku untuk setiap request. Permintaan yang mengubah data memakai POST dan CSRF, kecuali pembukaan chat support dan chat pesanan yang juga dapat melalui tautan biasa karena hanya membuka percakapan yang sama. Akun Gaia Care harus berupa akun staff aktif. Kartu produk disembunyikan ketika produk sudah tidak dijual, tetapi riwayat pesan tetap tersimpan.

Batas integrasi saat ini:

- Pesan sistem sudah tersedia pada service, tetapi belum dipanggil otomatis ketika status pesanan berubah.
- Pengiriman kartu produk tersedia melalui API, tetapi belum memiliki tombol pada antarmuka.
- Status online belum tersedia dan jumlah pesan belum dibaca pada navbar diperbarui saat halaman dimuat.
- Batas ukuran foto saat upload belum diterapkan khusus pada modul Chat.

### Alur penggunaan

1. Pengguna membuka percakapan dari detail produk, footer, detail pesanan, atau inbox.
2. Sistem mengambil percakapan yang sudah ada atau membuat percakapan baru, lalu membuka ruang chat.
3. `chat.js` mengirim pesan ke API. Service memvalidasi pesan, menyimpannya, dan menaikkan percakapan ke urutan teratas inbox.
4. Halaman lawan bicara mengambil pesan yang lebih baru melalui polling, lalu menandainya sudah dibaca.
5. Polling pada halaman pengirim mengubah status pesan menjadi **Read** dan menampilkan perubahan status penawaran.

Polling dipilih karena tidak memerlukan server ASGI tambahan. Aturan bisnis dipisahkan pada service agar Django Channels dapat ditambahkan kemudian tanpa menulis ulang aturan pesan, setelah dukungan ASGI dan WebSocket pada deployment dipastikan.

### Peta kode

| File | Isi |
| ---- | --- |
| `chat/models.py` | model `Conversation` dan `Message`, constraint percakapan unik, serta validasi isi pesan |
| `chat/services.py` | aturan memulai percakapan, mengirim pesan, penawaran, status baca, dan format data JSON |
| `chat/views.py`, `chat/urls.py` | halaman inbox dan ruang chat, pembuka percakapan, serta API internal |
| `chat/context_processors.py` | jumlah pesan belum dibaca untuk navbar |
| `chat/admin.py` | pemantauan percakapan dan pesan melalui Django Admin |
| `chat/migrations/` | skema percakapan dan pesan |
| `templates/chat/` | halaman inbox, empty state, skeleton, dan ruang chat |
| `static/js/chat.js`, `static/css/chat.css` | polling, pengiriman pesan, interaksi, dan styling |
| `chat/tests.py` | pengujian aturan chat, halaman, pintu masuk, dan identitas akun support |

### Rute

Semua rute berikut menggunakan awalan `/chat/`.

| URL | Method | Fungsi |
| --- | ------ | ------ |
| *(kosong)* | GET | inbox |
| `<pk>/` | GET | ruang chat |
| `start/<product_id>/` | POST | membuka chat produk |
| `support/` | GET, POST | membuka chat Gaia Care |
| `order/<order_id>/` | GET, POST | membuka chat pesanan |
| `api/conversations/` | GET | data inbox dengan parameter `q` dan `filter=unread` |
| `api/<pk>/messages/` | GET | pesan setelah `after`, status baca, dan status penawaran |
| `api/<pk>/messages/` | POST | mengirim pesan |
| `api/<pk>/offers/<message_id>/` | POST | menerima atau menolak penawaran |

## Modul Transaksi (Salma)

- Checkout dari shopping bag: alamat penerima, metode pembayaran, konfirmasi pesanan, dan reservasi produk selama 15 menit.
- Satu listing thrift mewakili satu barang. Reservasi mencegah checkout ganda pada barang yang sama; pesanan batal/kedaluwarsa melepas reservasi yang masih terkait dengan pesanan tersebut.
- Status transaksi mencakup active/awaiting payment, paid, in transit, completed, cancelled, dan expired. Riwayat pesanan tetap tersedia setelah pembatalan.
- Pembayaran diverifikasi manual oleh staff aktif. Buyer dapat membatalkan pesanan yang belum terverifikasi dan mengonfirmasi penerimaan setelah barang dikirim. Seluruh aksi perubahan status menggunakan POST dan CSRF.

Kode utama berada di `transaction/models.py`, `transaction/forms.py`, `transaction/views.py`, dan `transaction/urls.py`. Model pesanan bersama `AccountOrder` berada di `accounts/models.py`.

| Rute | Fungsi |
| --- | --- |
| `/transaction/checkout/`, `shipping/`, `payment/`, `confirmation/` | alur checkout dan ringkasan pesanan |
| `/transaction/orders/<order_id>/cancel/` | pembatalan oleh pemilik pesanan |
| `/transaction/orders/<order_id>/confirm-payment/` | verifikasi pembayaran oleh staff aktif |
| `/transaction/orders/<order_id>/ship/` | staff mengisi kurir/resi dan menandai pengiriman |
| `/transaction/orders/<order_id>/complete/` | buyer mengonfirmasi barang diterima |

### Integrasi My Orders

My Orders membaca `TransactionOrderState` dari modul Transaksi agar status Paid, Cancelled, dan Expired tidak ditampilkan sebagai Awaiting payment. Buyer bisa membatalkan pesanan yang belum terverifikasi, lalu mengonfirmasi penerimaan setelah barang dikirim. Konfirmasi pembayaran hanya tersedia bagi akun staff aktif melalui Orders > Manage Orders; buyer tidak dapat menandai dirinya sudah lunas. Staff mengisi kurir dan nomor resi sebelum menandai pengiriman. Pembayaran belum terhubung ke gateway otomatis.

Aksi memakai endpoint POST milik `transaction` dan kembali ke detail pesanan. Reservasi pesanan batal/kedaluwarsa dilepas hanya jika masih milik pesanan tersebut. Riwayat tetap terlihat, dan pesanan cancelled/expired tidak memblokir penghapusan akun. Snapshot lama tanpa state transaksi tetap dapat dibaca. Integrasi ini memerlukan migrasi app `transaction` sampai `0003_sync_order_state_choices`.

## Modul Review & Rating (Keisha)

Modul ini memungkinkan buyer memberikan penilaian atas pengalaman bertransaksi dengan seller. Review ditujukan kepada akun seller, sehingga ulasan dari pembelian produk thrift yang berbeda terkumpul pada seller yang sama.

### Fitur

- **CRUD review:** membuat, melihat, mengedit, dan menghapus review.
- **Rating bintang:** memilih rating 1-5 melalui klik atau keyboard.
- **Form review:** judul, komentar, pilihan anonim, dan aspek layanan seller.
- **Ringkasan rating:** rata-rata, jumlah review, dan distribusi bintang.
- **Filter dan sorting:** filter berdasarkan bintang, dengan urutan terbaru, rating tertinggi, atau paling Helpful.
- **Pagination:** enam review per halaman.
- **Helpful:** menandai atau membatalkan review yang dianggap membantu.
- **Balasan seller:** seller dapat menambahkan, memperbarui, dan menghapus balasannya.
- **Laporan review:** pengguna dapat melaporkan review kepada admin.
- **AJAX:** pengiriman form, filter, dan aksi pendukung tanpa reload, dengan pesan kesalahan dan fallback tanpa JavaScript.
- **Tampilan responsif:** mengikuti desain GAIA menggunakan template bersama, Bootstrap grid, dan CSS modul.

### Hak akses dan verifikasi pembelian

| Aksi | Ketentuan |
| ---- | --------- |
| Melihat review seller | tersedia bagi guest dan pengguna login |
| Membuat review | login dan memiliki pesanan `completed` untuk seller tersebut yang belum diulas |
| Mengedit atau menghapus review | hanya pembuat review |
| Membalas review | hanya seller yang menerima review |
| Menandai Helpful | pengguna login selain pembuat review dan seller yang dinilai |
| Melaporkan review | pengguna login selain pembuat review |
| Membuka Seller Reviews di My Account | seller yang login, untuk melihat review yang diterimanya |

Satu pesanan hanya dapat memiliki satu review pada satu waktu, dan pengguna tidak dapat mereview dirinya sendiri. Kepemilikan dan kelayakan pesanan diperiksa pada backend; identitas reviewer, seller, dan pesanan tidak dapat diganti melalui form edit.

Badge **Verified buyer** memeriksa kesesuaian buyer, seller, dan status pesanan aplikasi. Review lama atau data demo tanpa relasi pesanan tidak mendapat badge tersebut.

Modul ini menggunakan database Django untuk menyimpan review, melakukan filter, dan memeriksa kelayakan pesanan. Endpoint AJAX merupakan API internal aplikasi; modul ini tidak menggunakan public API eksternal khusus.

### Alur penggunaan

1. Buyer melakukan pembelian melalui modul Transaksi.
2. Setelah pesanan berstatus `completed`, detail My Orders menampilkan tombol **Review Seller**.
3. Buyer mengisi rating dan review.
4. Review tampil pada halaman seller.
5. Buyer dapat mengedit atau menghapus review miliknya.
6. Seller membuka **My Account → Seller Reviews** untuk melihat dan membalas review.

Rating seller pada halaman produk menjadi tautan ke halaman review seller. Perubahan status pembayaran dan pengiriman tetap ditangani modul Transaksi.

### Peta kode

| File | Isi |
| ---- | --- |
| `reviews/models.py` | model review, laporan, relasi pesanan, dan constraint database |
| `reviews/forms.py` | form review, pilihan pesanan, balasan, dan laporan |
| `reviews/purchases.py` | query pesanan yang memenuhi syarat untuk diulas |
| `reviews/views.py`, `reviews/urls.py` | pemrosesan request dan routing modul |
| `reviews/templatetags/` | komponen review pada akun, produk, dan pesanan |
| `reviews/management/commands/` | pembuatan data review demo |
| `templates/reviews/` | halaman dan partial template review |
| `static/js/reviews.js`, `static/css/reviews.css` | interaksi AJAX, styling, dan responsivitas |
| `reviews/tests.py`, `reviews/test_purchases.py` | pengujian backend dan integrasi pembelian |
| `reviews/e2e.py` | pengujian browser |
| `reviews/TDD.md` | catatan siklus TDD |

### Rute

Semua rute berikut menggunakan awalan `/reviews/`.

| URL | Fungsi |
| --- | ------ |
| `seller/<seller_id>/` | daftar dan ringkasan review seller |
| `seller/<seller_id>/create/` | membuat review berdasarkan pesanan yang memenuhi syarat |
| `order/<order_id>/create/` | membuat review dari detail pesanan |
| `account/` | review yang diterima seller yang login |
| `<review_id>/edit/` | mengedit review sendiri |
| `<review_id>/delete/` | konfirmasi dan penghapusan review sendiri |
| `<review_id>/helpful/` | menambah atau membatalkan Helpful |
| `<review_id>/reply/` | menyimpan balasan seller |
| `<review_id>/reply/delete/` | menghapus balasan seller |
| `<review_id>/report/` | melaporkan review |

## API dan Integrasi MVP

Tabel berikut mencatat integrasi yang tersedia pada kode MVP. Nilai environment menentukan apakah layanan tersebut aktif pada suatu deployment.

| API / teknologi | Status di kode saat ini | Pemakaian / tindak lanjut |
| --------------- | ----------------------- | ------------------------ |
| **Google OAuth 2.0 melalui `django-allauth`** | **Sudah terintegrasi** pada modul User. | Login Google menggunakan client ID/secret dari environment dan callback `/accounts/google/login/callback/`. Operasionalnya memerlukan konfigurasi Google Cloud dan PWS. |
| **Cloudinary (penyimpanan foto produk)** | **Kode tersedia**, aktif kalau variabel `CLOUDINARY_URL` diisi. Tanpa itu foto disimpan di folder `media/` seperti biasa. | Foto produk disimpan di Cloudinary supaya tidak hilang saat PWS membangun ulang aplikasi. Foto chat tetap di server agar privat. Ini layanan penyimpanan, bukan sumber data. |
| **Email Django / SMTP** | **Alur email tersedia**, default masih console backend. Ini mekanisme pengiriman email, bukan public API yang sudah terhubung ke vendor tertentu. | Email verifikasi/reset dicetak di terminal pada konfigurasi default. SMTP harus dikonfigurasi agar email benar-benar dikirim ke inbox. |

Endpoint JSON chat dan aksi aplikasi merupakan API internal. Pembayaran saat ini menggunakan verifikasi manual; belum ada integrasi gateway pembayaran, callback/webhook, atau mock payment API. Data seed dan snapshot demo bukan bukti keberhasilan integrasi layanan eksternal.

## Teknologi

- **Backend:** Python dan Django (arsitektur MTV).
- **Frontend:** Django Templates, HTML, CSS, JavaScript (dipecah per fitur), dan **HTMX** untuk filter search.
- **Database:** SQLite untuk pengembangan lokal dan PostgreSQL untuk konfigurasi produksi.
- **Autentikasi:** Django Authentication dan `django-allauth` untuk Google OAuth.
- **Gambar:** Pillow, media storage Django, dan Cloudinary (opsional) untuk foto produk.
- **Pengujian:** Django test, `coverage`, dan Playwright untuk functional test di browser.
- **Deployment:** PWS dengan GitHub Actions (test lebih dulu, baru deploy).

## Menjalankan Proyek secara Lokal

Jalankan perintah berikut dari folder repository.

**Windows (PowerShell):**

```powershell
python -m venv env
.\env\Scripts\python.exe -m pip install -r requirements-dev.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Jika `.env` sudah ada, gunakan konfigurasi yang ada tanpa menimpanya. Isi variabel yang diperlukan pada `.env` (terutama `SECRET_KEY`, supaya sesi login tidak hilang setiap server restart), lalu jalankan:

```powershell
$env:PRODUCTION='False'
.\env\Scripts\python.exe manage.py migrate
.\env\Scripts\python.exe manage.py runserver
```

**macOS / Linux:**

```bash
python3 -m venv env && source env/bin/activate
pip install -r requirements-dev.txt
cp -n .env.example .env
python manage.py migrate
python manage.py runserver
```

Buka `http://127.0.0.1:8000/` untuk mengakses aplikasi. Akun dapat dibuat melalui halaman registrasi. Untuk mengakses Django admin, buat superuser dengan `python manage.py createsuperuser`.

### Konfigurasi Integrasi

- **Google login:** isi `GOOGLE_CLIENT_ID` dan `GOOGLE_CLIENT_SECRET` pada environment aplikasi. Daftarkan callback `/accounts/google/login/callback/` dengan domain dan protokol yang sesuai pada Google Cloud. Untuk lokal gunakan `ACCOUNT_DEFAULT_HTTP_PROTOCOL=http`; pada PWS gunakan HTTPS.
- **Email:** default console backend menampilkan email di terminal. Konfigurasikan SMTP melalui variabel pada `.env.example` untuk mengirim email ke inbox.
- **Foto produk (Cloudinary):** kosongkan `CLOUDINARY_URL` untuk menyimpan foto di folder `media/`. Di PWS, isi dengan nilai dari dashboard Cloudinary (`cloudinary://API_KEY:API_SECRET@CLOUD_NAME`) lewat environment aplikasi, jangan lewat repository. Foto yang diunggah sebelum variabel diisi tidak berpindah otomatis dan perlu diunggah ulang.
- **Media lain:** Avatar baru memakai Cloudinary jika `CLOUDINARY_URL` tersedia, sementara foto chat tetap memakai media storage Django yang privat. Server deployment perlu menyediakan penyimpanan persisten dan akses URL media agar file tidak hilang saat redeploy.
- **Rahasia aplikasi:** `.env` lokal tidak ikut dipush ke GitHub. Environment aplikasi PWS dikonfigurasi terpisah dari secret GitHub Actions yang digunakan untuk deploy.

### Data Demo

Command berikut bersifat opsional untuk pengembangan lokal. Gunakan akun demo yang sudah dibuat:

```bash
python manage.py seed_products --username <username-akun-demo>
python manage.py seed_thrift_catalog --username <username-akun-demo>
python manage.py seed_account_demo --username <username-akun-demo>
python manage.py seed_reviews --username <username-akun-demo>
```

Data demo membantu memeriksa tampilan katalog dan halaman akun. Data tersebut bukan transaksi, pembayaran, atau review nyata.

### Katalog demo 100 produk

Jalankan `python manage.py seed_demo_products --username danariqbalabi` untuk membuat 100 listing sintetis bernomor. Command memakai ilustrasi proyek, memberi label data demo, dan dapat diulang tanpa menggandakan atau mengembalikan listing yang sudah dihapus. `--count` dapat diisi 1 sampai 100. Command 10 produk `seed_thrift_catalog` tetap tersedia.

Admin juga dapat membuka Django admin > Products > Add 100 Demo Products, memilih username seller aktif, lalu mengonfirmasi. Aksi hanya tersedia bagi staff yang memiliki izin menambah produk, kategori, dan foto, serta memerlukan POST dan CSRF. Pada rilis ini, migrasi `products.0007` mengisi 100 produk untuk akun aktif `danariqbalabi` bila akun tersebut sudah ada di database tujuan. Migrasi tidak membuat akun atau menghapus produk ketika dibalik. Gambar memakai storage produk yang dikonfigurasi; Cloudinary mempertahankannya antar-deploy.

## Pengujian

Jalankan pemeriksaan Django dan seluruh unit test proyek:

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

Untuk menguji satu app, tambahkan namanya, misalnya `python manage.py test products`. Untuk mengukur coverage modul Product secara terpisah:

```bash
python -m coverage run --branch --source=products --omit='products/test*.py,products/e2e.py,products/migrations/*' manage.py test products
python -m coverage report --show-missing
```

Konfigurasi `.coveragerc` bawaan repository hanya mengukur app `accounts`, jadi perintah di atas memakai opsi sendiri.

### Pengujian modul User

Jalankan tes modul User dan laporan coverage dari root repository:

```bash
python manage.py test accounts.tests --verbosity 2
python -m coverage run manage.py test accounts.tests
python -m coverage report --show-missing
python -m coverage html
```

Buka `htmlcov/index.html` untuk melihat baris dan cabang yang tercakup. Tes menggunakan database terpisah, email in-memory, dan mock pada integrasi tertentu. Skenarionya mencakup registrasi/login, validasi input, keunikan email, verifikasi dan kirim ulang email, profil/avatar, ganti/reset password, penghapusan akun, wishlist, My Products, pagination, CSRF, serta akses data antaruser. Persentase coverage harus dibaca dari hasil eksekusi terbaru; angka tersebut tidak membuktikan tampilan browser, Google OAuth, atau pengiriman SMTP nyata sudah diuji.

**Functional test (Playwright):** mensimulasikan pengguna di browser sungguhan, misalnya filter search lewat HTMX, add to bag, wishlist, edit dan hapus listing, serta tampilan di HP.

```bash
pip install -r reviews/requirements-dev.txt
python -m playwright install chromium
python manage.py test accounts.e2e products.e2e reviews.e2e --noinput
```

Kalau Chrome atau Edge sudah terpasang, set `GAIA_TEST_BROWSER` ke lokasi file aplikasinya agar tidak perlu mengunduh Chromium.

### Pengujian modul Chat

```bash
python manage.py test chat
python -m coverage run --branch --source=chat --omit='chat/tests.py,chat/migrations/*' manage.py test chat
python -m coverage report --show-missing
```

Skenario mencakup percakapan yang dipakai kembali, larangan chat pada produk sendiri, validasi pesan, akses peserta, alur penawaran, produk yang terjual atau terhapus, urutan inbox, pencarian, filter belum dibaca, status baca, halaman inbox dan ruang chat, pintu masuk chat, serta identitas akun Gaia Care. Tes berjalan pada database terpisah dan belum mencakup pengujian browser otomatis untuk polling.

### Pengujian modul Review & Rating

Pengujian mencakup CRUD, validasi input, autentikasi, kepemilikan, verifikasi pembelian, manipulasi ID, CSRF, anonimitas, ringkasan dan filter rating, Helpful, balasan, serta laporan. Tes browser mencakup AJAX, fallback tanpa JavaScript, navigasi keyboard, kegagalan jaringan, dan tampilan responsif.

```bash
python manage.py test reviews --noinput
pip install -r reviews/requirements-dev.txt
python -m playwright install chromium
python manage.py test reviews.e2e --noinput
```

CRUD awal dilindungi tes regresi. TDD diterapkan pada pengembangan dan perbaikan berikutnya melalui siklus tes gagal, implementasi atau perbaikan, lalu tes lulus. Tidak seluruh kode awal diklaim dibuat dengan TDD. Catatan lengkap tersedia pada [reviews/TDD.md](reviews/TDD.md).

## Alur Kerja Git

- **Branch per orang dan per fitur**, misalnya `feat/products` atau `feat/chat`; tidak ada yang commit langsung ke `main`.
- **Conventional commits:** `feat:`, `fix:`, `test:`, `ci:`, `refactor:`, `docs:`, dengan pesan yang menjelaskan perubahan.
- **Pull request ke `main`**, ditinjau teman satu tim sebelum di-merge. Konflik diselesaikan dengan merge `main` ke branch fitur dulu, lalu dites ulang.
- **GitHub Actions** menjalankan seluruh test pada setiap pull request; deploy ke PWS hanya berjalan kalau test lulus dan perubahan sudah masuk `main`.

## Auto deploy ke PWS

Workflow `.github/workflows/deploy.yml` terdiri dari tiga job:

1. **Run tests**: cek tidak ada migrasi yang tertinggal, jalankan seluruh unit test, dan tampilkan laporan coverage.
2. **Run browser tests**: jalankan functional test Playwright (`accounts.e2e`, `products.e2e`, `reviews.e2e`) di Chromium.
3. **Deploy Gaia to PWS**: berjalan hanya untuk push/merge ke `main`, dan hanya kalau dua job di atas lulus. Commit dikirim ke branch `master` PWS Gaia.

Dua job pertama juga berjalan di setiap pull request ke `main`. Deploy bisa dijalankan manual dari tab **Actions > Push to PWS > Run workflow**, dengan branch `main`.

Repository secret `PWS_URL` harus berisi URL Git PWS dengan kredensial proyek, dikelola melalui **Settings > Secrets and variables > Actions**. Jangan masukkan kredensial ke file repository. Workflow memakai `actions/checkout@v7`, mengambil seluruh riwayat Git untuk deploy, dan mengantre deployment agar tidak bertabrakan. Push tidak memakai force; riwayat PWS yang berbeda perlu disinkronkan sebelum deployment bisa lanjut.

Untuk merilis perubahan, push atau merge feature branch ke `main`, lalu cek hasil **Push to PWS** di tab Actions. Tidak perlu push PWS manual lagi. Build aplikasi tetap dijalankan oleh PWS setelah menerima push.

## Keamanan dan Konfigurasi Deployment

### Konfigurasi keamanan deployment

Set `PRODUCTION=True` dan `SECRET_KEY` acak baru (minimal 50 karakter) melalui environment PWS sebelum deploy. Key lama di riwayat repository harus dianggap bocor dan tidak digunakan kembali. Nilai secret tidak boleh dimasukkan ke GitHub atau log. Rotasi key membuat sesi/token lama tidak berlaku.

Mode produksi mematikan debug, mengaktifkan cookie secure, redirect HTTPS, dan HSTS. Proxy PWS harus meneruskan serta menimpa `X-Forwarded-Proto`; jangan mempercayai header langsung dari klien. Jalankan `python manage.py check --deploy` dengan konfigurasi produksi. PWS memakai endpoint `/media/` aplikasi untuk foto upload yang telah diverifikasi sebagai gambar, dengan tipe konten hasil deteksi dan `X-Content-Type-Options: nosniff`. File HTML/SVG dan path di luar folder gambar ditolak. Foto chat hanya dapat diakses peserta percakapan; jangan memintas pemeriksaan akses ini melalui proxy publik. Endpoint ini tetap bekerja dengan `DEBUG=False`. Penyimpanan media harus persisten antar-deploy.

Rujukan: [Django deployment checklist](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/).

### Integritas email akun

Email akun nonkosong memiliki unique index `LOWER(TRIM(email))` di database (SQLite/PostgreSQL). Aturan ini berlaku untuk registrasi biasa, Google/allauth, admin, serta penulisan langsung ke model. Akun sistem boleh tidak memiliki email. Sebelum migrasi, jalankan `python manage.py audit_account_emails`; bila ada duplikat lama, selesaikan kepemilikannya dahulu. Migrasi berhenti tanpa menggabungkan atau menghapus akun secara otomatis.

### Verifikasi dan identitas akun

Status verifikasi email dibaca dari `allauth.account.EmailAddress` untuk email akun saat ini. Migrasi memindahkan flag verifikasi profil lama tanpa menggabungkan akun. Pengguna dapat meminta ulang tautan melalui Account Settings; tautan berlaku 24 jam dan permintaan dibatasi satu kali per menit per akun, termasuk ketika berpindah browser atau pengiriman gagal. Mode produksi membuat tautan HTTPS meskipun upstream PWS menggunakan HTTP.

Username `gaiacare` dan username support yang dikonfigurasi tidak dapat dipilih oleh pengguna biasa. `GAIA_CARE_USER_ID` dapat menunjuk akun staff aktif yang disiapkan administrator; benturan username dengan akun biasa ditolak, tanpa menaikkan hak akun tersebut. Percakapan support lama yang salah tujuan memerlukan pemeriksaan admin.

## Pengembangan Setelah MVP

Setelah User, Product, Chat, Transaksi, dan Review & Rating selesai serta terintegrasi dengan baik, tim dapat melanjutkan:

- Community / Social Feed dan interaksi sosial.
- Outfit Generator dan rekomendasi berbasis AI.
- Wishlist lanjutan dan notifikasi favorit; wishlist dasar sudah termasuk dalam modul User pada MVP.
- Dashboard khusus, statistik, moderasi, dan pelaporan lanjutan.
- Peta/autocomplete alamat, Lemari pribadi, serta fitur pencarian, nego, dan notifikasi lanjutan di luar kebutuhan dasar MVP.
- Gateway pembayaran otomatis dan teknologi komunikasi real-time tambahan bila dibutuhkan.
- Penyimpanan cloud/persisten untuk jenis media yang belum menggunakannya, sesuai kebutuhan operasional.

Fitur-fitur tersebut bukan komitmen deliverable MVP dan tidak menjadi fokus pembagian tugas tahap pertama.

---

## Pernyataan Penggunaan AI (AI Disclosure)

Tim menggunakan AI sebagai asisten pemrograman dan mencatat penggunaannya secara terbuka. Bantuan mencakup penulisan kode, pengujian, dokumentasi, dan operasi pengembangan sesuai instruksi anggota tim. Penentuan kebutuhan, peninjauan hasil, serta tanggung jawab atas perubahan tetap berada pada pengembang masing-masing modul.

### Alat dan cakupan bantuan

| Alat | Dipakai oleh | Untuk apa |
| --- | --- | --- |
| **Claude Code** (asisten pemrograman dari Anthropic, dijalankan dari terminal/aplikasi desktop) | Kayla, modul Product | Menulis dan merapikan kode, menulis test, menambah animasi, menyusun CI, mereview kode, dan menjelaskan kode. |
| **OpenAI Codex / ChatGPT** | Danar, modul User / Authentication | Membantu memahami Django dan pembagian modul, menganalisis desain, menyusun dan meninjau implementasi akun, pengujian, integrasi, serta dokumentasi. |
| **Claude Code** (asisten pemrograman dari Anthropic, dijalankan dari ekstensi VS Code) | Deva, modul Chat dan integrasi awal login Google | Membantu merancang dan menyusun kode, membuat template, CSS, JavaScript, dan test, menelusuri bug, menguji di browser, memandu Git, menjelaskan kode, serta menyusun dokumentasi. |
| **OpenAI ChatGPT / Codex** | Keisha, modul Review & Rating | Membantu memahami Python dan Django, menyusun serta memperbaiki kode, menyesuaikan desain, menyusun pengujian dan dokumentasi, serta memandu Git. |
| **ChatGPT** | Salma, modul Transaksi | Membantu debugging, memahami hasil pengujian, memperbaiki kode berdasarkan hasil tersebut, serta memahami konsep dan alur implementasi transaksi. |

### Bantuan AI untuk Product (Kayla)

Catatan penggunaan Claude Code mencakup penulisan dan perapian kode, penulisan test, penambahan animasi, penyusunan CI, review kode, serta penjelasan kode. Rincian strategi prompt, keterbatasan, dan pekerjaan manual modul Product belum diisi pada catatan sumber.

### Bantuan AI untuk User (Danar)

- Membaca referensi Gaia User dan Gaia Design System, memetakan alur akun, serta menjelaskan penerapannya pada Django Templates, CSS, dan JavaScript.
- Membantu pengembangan dan peninjauan form, view, model, template, serta pengujian untuk registrasi/login, profil dan avatar, verifikasi email, keamanan dan penghapusan akun, wishlist, My Products, serta tampilan My Orders.
- Membantu audit akses berdasarkan kepemilikan, validasi input, email duplikat, akun Google tanpa password lokal, tautan email di belakang proxy PWS, dan ketergantungan antar-modul.
- Menjelaskan unit test dan coverage, menjalankan pemeriksaan lokal, membantu operasi Git yang diminta, serta merapikan dokumentasi modul User.

Rekaman percakapan yang disertakan oleh pengembang: [Percakapan Codex/ChatGPT untuk modul User](https://chatgpt.com/s/cx_6ae4a2e5c8bc81918c1238f575ae4137).

### Bantuan AI untuk Chat (Deva)

- AI membantu memetakan frame chat pada Figma menjadi kebutuhan data, halaman, dan alur antarmuka.
- AI membantu merancang dan menyusun kode model, service, view, URL, serta API internal chat. Sebagian kode diterapkan oleh pengembang dari contoh yang diberikan, dan sebagian diterapkan langsung oleh AI atas instruksi pengembang.
- AI membuatkan bagian teknis berupa template inbox dan ruang chat, CSS, JavaScript polling, interaksi penawaran, serta test modul.
- AI membantu menghubungkan chat dengan detail produk, navbar, area akun, footer, dan detail pesanan.
- AI membantu menelusuri bug, menguji alur chat di browser pada salinan database, memandu operasi Git, menjelaskan kode, menambahkan komentar singkat untuk pembelajaran, serta menyusun dokumentasi modul.

Pada modul User, AI juga membantu integrasi awal login Google menggunakan `django-allauth`.

### Bantuan AI untuk Review & Rating (Keisha)

- AI membantu memahami Python dan Django, menulis serta memperbaiki kode, menyesuaikan desain, menyusun pengujian dan dokumentasi, serta memberikan panduan Git.
- AI membantu pengembangan model, form, view, URL, template, CSS, dan JavaScript untuk CRUD review, pilihan bintang, ringkasan dan filter rating, AJAX, Helpful, balasan seller, laporan, serta verifikasi pembelian.
- AI membantu integrasi dengan akun, produk, dan pesanan, penyesuaian Figma, serta pemeriksaan navbar dan tampilan mobile.
- AI membantu menyusun tes, menganalisis kegagalan, memperbaiki implementasi, dan menyiapkan paket pembaruan. Sebagian pengujian juga dijalankan AI pada salinan kode. Implementasi mendapat bantuan AI secara langsung dan tidak diklaim seluruhnya ditulis manual.

### Bantuan AI untuk Transaksi (Salma)

- AI membantu mengidentifikasi dan memperbaiki kesalahan pada kode program.
- AI membantu memahami hasil pengujian serta memperbaiki kode berdasarkan hasil tersebut.
- AI membantu memahami konsep dan alur implementasi fitur transaksi.

### Strategi prompt

Untuk modul User, konteks diberikan berupa file proyek, referensi desain, materi tutorial, dan kebutuhan fitur. Permintaan dilakukan bertahap: membaca dan menganalisis terlebih dahulu, menjelaskan pilihan implementasi, lalu melakukan pekerjaan yang diminta. Audit dipersempit ke modul User saat diperlukan, dan temuan dibedakan antara tanggung jawab akun dengan integrasi Product, Transaksi, Chat, serta Review & Rating.

Untuk modul Chat, konteks yang diberikan berupa repository, desain Figma, hasil terminal, dan keputusan pengembang. Pengerjaan dilakukan bertahap dari model, service, API, tampilan, hingga integrasi, dengan pratinjau kode pada banyak tahap serta penjelasan alur untuk dipelajari.

Untuk modul Review & Rating, konteks yang diberikan berupa ketentuan tugas, repository, desain Figma, potongan kode, dan hasil terminal. Pengerjaan dilakukan bertahap dari fitur sederhana untuk dipelajari, kemudian dilengkapi sesuai kebutuhan modul. Perubahan pada bagian bersama dibahas untuk membatasi dampaknya terhadap modul anggota lain.

Untuk modul Transaksi, permintaan disertai penjelasan masalah, pesan error, dan hasil pengujian. Penjelasan alur kode diminta sebelum perubahan diterapkan, dan solusi diminta secara bertahap serta spesifik pada bagian kode yang perlu diperbaiki.

### Keterbatasan AI yang ditemui

Pada modul User, saran awal AI perlu dicocokkan dengan versi kode terbaru dan pembagian tugas tim. Contohnya, audit sempat mencampur kekurangan akun dengan alur transaksi yang merupakan tanggung jawab modul lain. Coverage 100% juga tidak menjamin semua perilaku benar: audit lanjutan menemukan kasus khusus pada registrasi bersamaan, verifikasi email, akun Google, dan penghapusan akun dengan penjualan aktif. Hasil tes lokal tidak menjadi bukti bahwa konfigurasi OAuth/SMTP di PWS atau seluruh tampilan browser telah berfungsi.

Pada modul Chat, hasil awal AI tetap memerlukan pemeriksaan. Test menemukan fungsi pratinjau pesan yang gagal pada pesan teks, urutan inbox sempat hilang ketika query memakai agregasi, dan script debug AI sempat meninggalkan data uji pada database lokal sehingga harus dibersihkan. Hasil test lokal juga tidak menjadi bukti bahwa seluruh alur sudah berjalan pada PWS.

Pada modul Review & Rating, saran AI perlu dicocokkan dengan versi kode, struktur template, dan desain proyek. Pengujian lokal tidak otomatis membuktikan migrasi, data, dan konfigurasi PWS sudah benar. Tes dan coverage tidak menjamin aplikasi bebas seluruh bug atau celah keamanan. Verifikasi review menggunakan catatan pesanan aplikasi, bukan bukti pembayaran dari bank atau payment gateway.

Pada modul Transaksi, saran kode dari AI terkadang belum sepenuhnya sesuai dengan model, relasi, atau implementasi yang sudah ada. Perubahan yang disarankan juga dapat menimbulkan masalah baru jika diterapkan tanpa memeriksa bagian lain yang terdampak. Selain itu, solusi yang benar secara sintaks belum tentu sesuai dengan kebutuhan fungsional proyek.

### Peran pengembang dan pemeriksaan hasil

Untuk modul User, Danar menentukan kebutuhan, memberikan referensi dan konteks, membahas kelayakan serta pembagian fitur, dan mengoordinasikan integrasi dengan anggota tim. Percakapan juga mencakup peninjauan hasil coverage yang dijalankan pengembang. Bantuan AI mencakup kode dan dokumentasi; tidak seluruh implementasi diklaim ditulis manual. Pemeriksaan akhir terhadap perubahan, kesesuaian dengan tugas, dan perilaku aplikasi tetap menjadi tanggung jawab pengembang modul.

Untuk modul Chat, Deva menentukan cakupan fitur berdasarkan Figma dan kebutuhan tugas, memilih jenis percakapan dan pesan, memutuskan penggunaan polling, meninjau pratinjau kode, menguji alur secara manual menggunakan dua akun, menjalankan perintah Git, serta mengoordinasikan perubahan pada file bersama. Bantuan AI mencakup kode, test, dan dokumentasi; tidak seluruh implementasi diklaim ditulis manual. Pemeriksaan akhir dan tanggung jawab atas perubahan tetap berada pada pengembang modul.

Untuk modul Review & Rating, Keisha menentukan kebutuhan dan batas fitur, memberikan referensi, meminta revisi, menerapkan perubahan, menjalankan perintah Git serta tes, dan mempelajari alur kode melalui penjelasan dan latihan. Pengujian manual lokal mencakup checkout pesanan uji, perubahan status melalui admin, pembuatan, pengeditan, dan penghapusan review, serta pemeriksaan review dan balasan dari akun seller. Data demo diberi label sintetis dan tidak diklaim sebagai transaksi atau ulasan nyata. Tanggung jawab atas perubahan yang dikumpulkan tetap berada pada pengembang modul.

Untuk modul Transaksi, Salma menentukan kebutuhan dan ruang lingkup fitur, serta menyesuaikan kode dengan struktur dan kebutuhan proyek Gaia. AI menjadi alat pendukung dalam proses pengembangan, sedangkan tanggung jawab atas kualitas dan hasil akhir tetap berada pada pengembang modul.

<!-- Anggota lain dapat menambahkan disclosure berdasarkan penggunaan AI yang benar-benar dilakukan pada modul masing-masing. -->

---

**Gaia — A circular fashion marketplace where every piece gets a second chance.**

### Foto katalog contoh

Migrasi `products.0008` memperbarui 100 listing contoh milik `danariqbalabi` dengan nama barang tanpa awalan nomor dan 100 foto referensi berbeda sesuai kategori. ID/slug, status penjualan, dan riwayat pesanan tetap dipertahankan. Sumber metadata/foto tercatat di `static/images/demo-catalog/SOURCES.md` dan `products/demo_catalog_photos.json`; hak gambar tetap pada pemiliknya. Ini data demonstrasi, bukan barang nyata yang dijual. Tombol admin memakai foto terbaru; CLI dapat memakai `--natural-photos`.

### Interaktivitas dan tes browser modul User

Form registrasi/login, profil dan avatar, wishlist remove/undo, ganti password, pengiriman ulang email, konfirmasi penghapusan akun, serta navigasi/pagination akun memakai AJAX HTML melalui `static/js/account-ajax.js`. Respons tetap dirender Django dengan escaping dan CSRF; tanpa JavaScript, form dan link biasa tetap bekerja. Navigasi menyimpan history browser, style halaman dimuat bila diperlukan, submit ganda dicegah, dan kegagalan jaringan/403 mempertahankan input serta menampilkan pesan. Google OAuth tetap mengikuti navigasi autentikasi provider.

Tes `accounts.e2e` menjalankan 12 skenario di Chromium/Chrome, memeriksa penanda JavaScript yang akan hilang jika terjadi reload penuh. Cakupannya termasuk mobile 390px, avatar, validasi gagal, wishlist pagination/remove/undo, hapus akun/listing, password/logout, resend cooldown, CSRF, jaringan gagal/retry, privasi, dan fallback tanpa JavaScript. CI browser juga menjalankan suite ini. Jalankan `python manage.py test accounts.e2e --noinput` setelah menginstal `reviews/requirements-dev.txt` dan Chromium. `GAIA_TEST_BROWSER` dapat menunjuk Chrome/Edge lokal.

Migrasi `accounts.0007` menyelaraskan aturan username tidak peka huruf besar/kecil di database. Jika ada username lama yang hanya berbeda kapitalisasi, migrasi berhenti tanpa menggabungkan atau mengganti nama akun otomatis. Registrasi memvalidasi password terhadap nama yang benar-benar dimasukkan; benturan username setelah validasi ditampilkan sebagai error form.

### Persiapan demo modul User

- Jelaskan alur URL -> view -> form -> model -> template, lalu bagaimana fetch mengganti bagian halaman tanpa reload.
- Demo registrasi, validasi profil yang gagal, upload avatar, wishlist remove/undo, dan hapus akun pada akun demo yang tidak punya pesanan aktif.
- Jelaskan mengapa form tetap divalidasi server, CSRF dipertahankan, queryset dibatasi pemilik, dan unique index database diperlukan meskipun form sudah mengecek duplikat.
- Latihan live coding: menambah validasi panjang nomor telepon, mengubah ukuran pagination, atau menambah field profil beserta migration/form/template/test. Kerjakan pada branch latihan dan database lokal.
- Coverage dan browser test bukan bukti TDD. Proyek tidak mengklaim Red-Green-Refactor tanpa bukti riwayat Git. Nilai demo/live coding ditentukan dari pemahaman dan pekerjaan mandiri saat penilaian.

### Perlindungan akun dan perbaikan navigasi

- Login dibatasi 10 percobaan per akun dan 60 per alamat IP dalam 10 menit; username/email akun yang sama memakai bucket yang sama. Reset password dibatasi 3 permintaan per email dan 20 per IP per jam. Respons penolakan berupa HTTP 429 dengan `Retry-After`, termasuk untuk email yang tidak terdaftar. Bucket disimpan di database lintasworker; identitas/IP disimpan sebagai hash, bukan teks asli. Alamat IP berasal dari `REMOTE_ADDR`, bukan header klien yang dapat dipalsukan. Bucket kedaluwarsa direset pada pemakaian berikutnya.
- Setelah autentikasi AJAX memutar CSRF, seluruh hidden token yang masih tampil ikut diperbarui, termasuk form shopping bag. Navigasi Back/Forward membatalkan fetch lama dan mengabaikan respons yang kedaluwarsa.
- Nomor telepon profil harus berisi 8-15 digit, boleh diawali `+`, dan boleh menggunakan spasi/kurung/hyphen saat input; nilai disimpan dalam bentuk digit yang dinormalisasi. Wishlist menyembunyikan produk sold atau soft-deleted dan menampilkannya kembali jika listing dipulihkan.
- Avatar baru disimpan di Cloudinary ketika `CLOUDINARY_URL` tersedia; pengujian selalu memakai storage lokal. Path avatar lokal lama tetap bisa dibaca selama filenya tersedia. Untuk menyalin avatar lama ke Cloudinary, jalankan `python manage.py persist_avatars --dry-run`, lalu `python manage.py persist_avatars` pada environment deployment. Command mempertahankan backup lokal dan melewati file yang sudah dipindah. File yang sudah hilang pada deploy sebelumnya tidak dapat dipulihkan tanpa backup atau upload ulang.

Perubahan ini memerlukan migrasi `accounts.0008_auth_throttle_persistent_avatar`. Tes browser akun juga membuktikan hapus bag setelah login dan Back saat fetch tertunda.

## API User untuk Gaia Mobile

Fitur mobile tambahan di `/api/accounts/`:

- `GET /google/` memberi OAuth client ID publik dari konfigurasi Google Gaia. `POST /google/` memverifikasi `id_token` Google dan mengembalikan token DRF beserta profil.
- `GET /products/?status=sold&page=1` menampilkan listing milik pengguna yang terautentikasi. Status opsional adalah `available` atau `sold`.
- `POST /me/deletion-code/` mengirim kode 6 digit ke email terverifikasi akun tanpa password. `DELETE /me/` menerima kode tersebut bersama konfirmasi penghapusan. Kode kedaluwarsa dalam 15 menit dan terikat ke token DRF.

Jalankan `python manage.py migrate` saat deploy untuk membuat tabel kode penghapusan. Konfigurasi email produksi diperlukan untuk mengirim kode. Daftarkan application ID dan sertifikat APK di proyek Google Cloud yang sama dengan OAuth client server Gaia.

Backend menyediakan DRF pada `/api/accounts/` dengan database User/Profile/WishlistItem yang sama dengan halaman web. Flutter pendamping: https://github.com/Gaia-sustainable-curated-thrift/gaia-mobile/tree/feat/user-api-integration.

| Metode | Route relatif terhadap `/api/accounts/` | Fungsi |
| --- | --- | --- |
| POST | `register/` | `full_name`, `email`, `password1`, `password2`; mengembalikan token dan user |
| POST | `login/` | `username` (email/username), `password`; mengembalikan token dan user |
| POST | `logout/` | Cabut token mobile; respons 204 |
| GET, PATCH, DELETE | `me/` | Profil sendiri; PATCH field profil, DELETE dengan password, confirmation DELETE, acknowledge true |
| GET | `wishlist/?page=1` | Pagination 12 item: count, next, previous, results |
| POST | `wishlist/products/<product_id>/` | Simpan produk tersedia milik pengguna lain |
| DELETE | `wishlist/<item_id>/` | Soft delete favorit sendiri |
| POST | `wishlist/<item_id>/restore/` | Undo favorit sendiri |
| POST | `verify/resend/` | Kirim ulang email verifikasi, cooldown 60 detik |
| POST | `password/change/` | old_password, new_password1, new_password2; mencabut token |
| POST | `password/reset/` | email; tautan menuju form reset web |

Endpoint privat memakai `Authorization: Token <token>`, tanpa cookie/session browser. Web tetap memakai CSRF dan session. Form web dipakai ulang untuk validasi nama, email unik, profil, password, serta konfirmasi penghapusan. Pembatasan login/reset berbagi bucket database dengan web, termasuk identitas email/username yang mengacu ke akun sama. Endpoint register juga dibatasi per IP. Respons akun diberi Cache-Control no-store.

Satu token DRF per akun: logout mobile mencabut token pada seluruh perangkat mobile akun tersebut, tidak mengakhiri sesi browser. Perubahan password dari web/mobile mencabut token lama. Login Google dan konfirmasi penghapusan akun eksternal tetap melalui web; DELETE API menolak akun tanpa password lokal. Penghapusan akun lokal tetap menolak pesanan pembelian/penjualan aktif. Token juga diterima oleh endpoint DRF Product, dengan izin kepemilikan yang tetap berlaku.

Deploy:

1. Merge branch backend `feat/user-mobile-api` setelah review dan CI.
2. Jalankan `python manage.py migrate` pada database deployment untuk tabel `authtoken` bawaan DRF. Tidak ada perubahan skema model User milik proyek.
3. Deploy aplikasi web. Workflow PWS saat ini dipicu oleh push ke `main`, sehingga push branch fitur saja belum membuat endpoint publik aktif.
4. Pastikan layanan email/SMTP dikonfigurasi. Reset/verifikasi mengirim tautan ke halaman web yang sudah ada.
5. Jalankan Flutter dengan GAIA_USER_API_BASE_URL menunjuk URL lengkap `/api/accounts/` dengan trailing slash. Default menggunakan situs PWS Gaia.

Pengujian:

```bash
python manage.py test accounts.test_api accounts.tests products.tests --noinput
python manage.py makemigrations --check --dry-run
```

Pengujian API mencakup registrasi dan validasi unik, login email/username, profil pribadi/read-only email, token logout/password, wishlist lintasuser, cooldown, dan penghapusan dengan pesanan aktif. Smoke test HTTP nyata kode Dart tersedia di `tool/user_api_smoke.dart` pada repository mobile; jalankan hanya dengan backend/database lokal terisolasi dan backend email in-memory. Uji lokal tidak membuktikan deployment PWS atau pengiriman email produksi.
