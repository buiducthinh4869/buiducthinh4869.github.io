/* i18n.js — English / Vietnamese interface.
   The language comes from ?lang=en|vi, then the saved choice, then the browser language.
   L(vi, en) picks the text for the current language; static text in index.html is translated
   from the table below (text nodes and title/placeholder attributes) or from data-en attributes. */
(function () {
  'use strict';
  let saved = null;
  try { saved = JSON.parse(localStorage.getItem('mlweb.lang') || 'null'); } catch (e) { /* */ }
  const q = new URLSearchParams(location.search).get('lang');
  const nav = (navigator.languages && navigator.languages[0]) || navigator.language || 'en';
  const lang = (q === 'en' || q === 'vi') ? q : (saved === 'en' || saved === 'vi') ? saved : (/^vi\b/i.test(nav) ? 'vi' : 'en');
  if (q === 'en' || q === 'vi') { try { localStorage.setItem('mlweb.lang', JSON.stringify(q)); } catch (e) { /* */ } }
  window.ML_LANG = lang;
  window.L = (vi, en) => (lang === 'en' && en != null ? en : vi);
  document.documentElement.lang = lang;

  const D = {
    'TRỢ GIÚP': 'HELP',
    'Lưu (Ctrl+S)': 'Save (Ctrl+S)',
    'Hoàn tác (Ctrl+Z)': 'Undo (Ctrl+Z)',
    'Làm lại (Ctrl+Y)': 'Redo (Ctrl+Y)',
    'Trợ giúp': 'Help',
    'Tìm trong tài liệu (vd: fsolve)': 'Search documentation (e.g. fsolve)',
    'Tạo script mới (Ctrl+N)': 'New script (Ctrl+N)',
    'Tạo mới': 'New',
    'Mở tệp .m / .csv từ máy tính': 'Open .m / .csv files from your computer',
    'Tải tệp đang mở về máy': 'Download the open file',
    'Tải xuống': 'Download',
    "Tải cả một thư mục code (vd. CompEcon) vào Current Folder, giữ nguyên thư mục con; sau đó dùng addpath(genpath('tên_thư_mục'))": "Upload a whole code folder (e.g. CompEcon) into the Current Folder, keeping subfolders; then use addpath(genpath('folder_name'))",
    'Tải thư mục lên…': 'Upload folder…',
    'Làm việc trực tiếp với một thư mục trên máy (Chrome/Edge)': 'Work directly in a folder on your computer (Chrome/Edge)',
    'Mở thư mục…': 'Open folder…',
    'Nhập dữ liệu CSV/TXT/MAT vào Current Folder': 'Import CSV/TXT/MAT/XLSX data into the Current Folder',
    'Lưu toàn bộ Workspace ra tệp .mat': 'Save the whole Workspace to a .mat file',
    'Xóa toàn bộ biến (clear)': 'Clear all variables (clear)',
    'Chạy script đang mở (F5)': 'Run the open script (F5)',
    'Dừng chương trình đang chạy (Ctrl+C)': 'Stop the running program (Ctrl+C)',
    'Xóa Command Window (clc)': 'Clear the Command Window (clc)',
    'Đóng tất cả figure (close all)': 'Close all figures (close all)',
    'Mở các mô hình mẫu': 'Open the example models',
    'Chạy code bằng Python trên máy của bạn (econlab_local.py): nhanh hơn, dùng hết RAM, đọc dữ liệu lớn từ thư mục trên máy': 'Run code with the Python on your computer (econlab_local.py): faster, all your memory, reads large data from a folder on your computer',
    'Ví dụ': 'Examples',
    'Khôi phục bố cục mặc định': 'Restore the default layout',
    'Layout mặc định': 'Default layout',
    'Tăng cỡ chữ': 'Larger font',
    'Cỡ chữ +': 'Font +',
    'Giảm cỡ chữ': 'Smaller font',
    'Cỡ chữ −': 'Font −',
    'Bật/tắt giao diện tối': 'Dark theme on/off',
    'Giao diện tối': 'Dark theme',
    'Mở các tệp .m/.mod/.csv từ một kho GitHub công khai': 'Open .m/.mod/.csv files from a public GitHub repository',
    'Mở từ GitHub…': 'Open from GitHub…',
    'Mở một tệp .zip (gói nhân rộng kết quả, replication package) vào Current Folder': 'Open a .zip file (e.g. a replication package) into the Current Folder',
    'Mở tệp .zip…': 'Open .zip…',
    'Tải toàn bộ Current Folder (code, dữ liệu, kết quả) về máy thành một tệp .zip để lưu dự phòng': 'Download the whole Current Folder (code, data, results) as a .zip backup',
    'Tải thư mục (.zip)': 'Download folder (.zip)',
    'Danh sách hàm được hỗ trợ': 'List of supported functions',
    'Hướng dẫn nhanh': 'Quick start',
    'Giới thiệu & miễn trừ trách nhiệm': 'About & disclaimer',
    'Giới thiệu': 'About',
    'Chọn biến trong Workspace': 'Select variables in the Workspace',
    '(Ctrl+click để chọn 2–3 biến)': '(Ctrl+click to select 2–3 variables)',
    'PLOTS: chọn biến rồi bấm loại đồ thị': 'PLOTS: select variables, then a plot type',
    'Vẽ trong figure mới': 'Plot in a new figure',
    'Chuyển thành chú thích (Ctrl+R)': 'Comment (Ctrl+R)',
    'Bỏ chú thích (Ctrl+T)': 'Uncomment (Ctrl+T)',
    'Thụt lề tự động (Ctrl+I)': 'Smart indent (Ctrl+I)',
    'Tìm / thay thế (Ctrl+F)': 'Find / replace (Ctrl+F)',
    'Đi tới dòng (Ctrl+G)': 'Go to line (Ctrl+G)',
    'Chèn ngắt section %%': 'Insert a %% section break',
    'Chạy section hiện tại (Ctrl+Enter)': 'Run the current section (Ctrl+Enter)',
    'Chạy section và chuyển sang section kế (Ctrl+Shift+Enter)': 'Run section and advance (Ctrl+Shift+Enter)',
    'Chạy đoạn đang chọn (F9)': 'Run the selection (F9)',
    'Chạy (F5)': 'Run (F5)',
    'Dừng': 'Stop',
    'Live View: chạy script và hiển thị lời giải thích, kết quả, đồ thị và công thức LaTeX ($...$) xen kẽ code, như Live Editor': 'Live View: run the script and show its comments, output, figures and LaTeX ($...$) next to the code, like the Live Editor',
    'Tạo đường link chứa code của tệp đang mở để gửi cho người khác': 'Create a link that contains the code of the open file, to send to someone',
    'TÀI LIỆU': 'DOCUMENTATION',
    'THÔNG TIN': 'INFORMATION',
    'Quay lại': 'Back',
    'Tiến': 'Forward',
    'Lên thư mục cha': 'Up one folder',
    'Chi tiết': 'Details',
    'Tạo script mới': 'New script',
    'Tải tệp lên': 'Upload files',
    'Tùy chọn': 'Options',
    'Chọn tệp để xem mô tả': 'Select a file to see its details',
    'Thu nhỏ/mở rộng': 'Minimize/maximize',
    'Chưa mở tệp nào': 'No file open',
    'Mở một mô hình mẫu': 'Open an example model',
    'Lưu ảnh PNG': 'Save as PNG',
    'Tách figure ra cửa sổ nổi': 'Undock the figure',
    'Đóng figure đang xem': 'Close this figure',
    'Xóa (clc)': 'Clear (clc)',
    'Gõ lệnh MATLAB rồi Enter. ↑/↓: lịch sử lệnh, Tab: gợi ý tên hàm/biến': 'Type a command and press Enter. ↑/↓: history, Tab: complete names',
    'Xóa toàn bộ biến': 'Clear all variables',
    'Nhấp để đưa vào Command Window · nhấp đúp để chạy lại ·': 'Click to copy to the Command Window · double-click to run again ·',
    'xóa lịch sử': 'clear history',
    'Đang khởi động…': 'Starting…',
    'Trình mô phỏng phục vụ nghiên cứu — kết quả tham khảo, không thay thế MATLAB®': 'Teaching simulator — results for reference only; not MATLAB® and not affiliated with MathWorks',
  };
  const norm = (s) => s.replace(/\s+/g, ' ').trim();

  function translateDom(root) {
    if (lang !== 'en') return;
    root.querySelectorAll('[data-en]').forEach((el) => { el.innerHTML = el.getAttribute('data-en'); });
    root.querySelectorAll('[title],[placeholder],[aria-label]').forEach((el) => {
      for (const a of ['title', 'placeholder', 'aria-label']) {
        const v = el.getAttribute(a);
        if (v && D[norm(v)]) el.setAttribute(a, D[norm(v)]);
      }
    });
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (w.nextNode()) nodes.push(w.currentNode);
    for (const n of nodes) {
      const t = norm(n.nodeValue);
      if (t && D[t]) n.nodeValue = n.nodeValue.replace(/\S[\s\S]*\S|\S/, D[t]);
    }
  }
  window.MLI18N = { lang, translateDom, dict: D };
  if (lang === 'en') {
    document.title = 'EconLab — run MATLAB®-language code in your browser (for teaching and learning)';
    const md = document.querySelector('meta[name="description"]');
    if (md) md.setAttribute('content', 'A free, non-commercial browser simulator for running MATLAB-language code (NumPy/SciPy via WebAssembly), for teaching and learning. Results are for reference only. Not affiliated with MathWorks.');
    translateDom(document.body);
  }
  // language switch in the toolstrip
  const box = document.querySelector('.ts-quick');
  if (box) {
    const b = document.createElement('button');
    b.className = 'qa lang-switch';
    b.textContent = lang === 'en' ? 'VI' : 'EN';
    b.title = lang === 'en' ? 'Tiếng Việt' : 'English';
    b.addEventListener('click', () => {
      const nl = lang === 'en' ? 'vi' : 'en';
      let ok = false;
      try { localStorage.setItem('mlweb.lang', JSON.stringify(nl)); ok = JSON.parse(localStorage.getItem('mlweb.lang')) === nl; } catch (e) { /* */ }
      const u = new URL(location.href);
      if (ok) u.searchParams.delete('lang'); else u.searchParams.set('lang', nl); // no storage: keep the choice in the URL
      location.href = u.pathname + u.search + u.hash;
    });
    box.insertBefore(b, box.firstChild);
  }
})();
