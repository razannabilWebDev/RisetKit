import type { ShellStrings } from "../en/shell";

export const id: ShellStrings = {
  appName: "RisetKit",
  tagline: "Riset lebih cerdas. Verifikasi semuanya.",
  nav: {
    projects: "Proyek",
    literature: "Literatur",
    documents: "Dokumen",
    matrix: "Matriks Literatur",
    settings: "Pengaturan",
  },
  topbar: {
    workspace: "Ruang kerja",
    language: "Bahasa",
  },
  health: {
    checking: "Memeriksa API…",
    ok: "API terhubung",
    degraded: "Database tidak tersedia",
    unavailable: "API tidak dapat dijangkau",
  },
  welcome: {
    title: "Ruang kerja riset Anda",
    body: "Buat proyek untuk mulai mengumpulkan literatur dan dokumen. Alur riset hadir pada tahap berikutnya.",
  },
  common: {
    loading: "Memuat…",
    error: "Terjadi kesalahan",
    comingSoon: "Bagian ini belum tersedia.",
  },
  projects: {
    nameLabel: "Nama proyek",
    namePlaceholder: "mis. Tinjauan Literatur 2026",
    create: "Proyek baru",
    creating: "Membuat…",
    empty: "Belum ada proyek. Buat satu untuk mulai.",
  },
  literature: {
    searchLabel: "Cari literatur",
    searchPlaceholder: "Masukkan kata kunci, mis. pembelajaran berbasis bukti",
    search: "Cari",
    searching: "Mencari…",
    noResults: "Tidak ada hasil. Coba kata kunci lain.",
    save: "Simpan ke proyek",
    saved: "Paper disimpan ke proyek.",
    duplicateSaved: "Kemungkinan duplikat — paper yang lama tetap dipakai.",
    completeness: "Kelengkapan metadata",
    activeProject: "Proyek aktif:",
    selectProjectFirst: "Buka atau buat proyek sebelum menyimpan paper.",
    savedPapers: "Paper tersimpan",
    noSavedPapers: "Belum ada paper di proyek ini.",
  },
};
