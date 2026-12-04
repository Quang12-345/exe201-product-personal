import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../features/auth/context/AuthContext.jsx'
import { HOME_BY_ROLE } from '../features/auth/services/authService.js'
import {
  SparklesIcon, BookOpenIcon, FileTextIcon, CheckIcon, CheckCircleIcon,
  ShieldIcon, BookmarkIcon, GraduationCapIcon, UploadCloudIcon,
  MenuIcon, XIcon, PlusIcon, SearchIcon, UsersIcon,
} from '../components/common/icons.jsx'
import StudyMindLogo from '../components/common/StudyMindLogo.jsx'
import './HomePage.css'

const examples = [
  {
    label: 'Hiểu kiến thức', question: 'Giải thích giúp mình phương pháp học chủ động nhé?',
    intro: 'Học chủ động là khi bạn trực tiếp tham gia vào quá trình tiếp thu kiến thức, thay vì chỉ đọc hoặc nghe thụ động.',
    points: ['Tự đặt câu hỏi sau mỗi phần kiến thức.', 'Diễn giải lại nội dung bằng ngôn ngữ của bạn.', 'Vận dụng điều đã học vào một ví dụ thực tế.'],
    source: 'Cẩm nang phương pháp học tập', excerpt: 'Người học chủ động đặt câu hỏi, diễn giải và vận dụng kiến thức để xây dựng sự hiểu biết của bản thân.',
  },
  {
    label: 'Tóm tắt tài liệu', question: 'Tóm tắt cho mình những ý chính về học chủ động.',
    intro: 'Nội dung có thể được tóm tắt thành ba ý chính để bạn dễ ghi nhớ:',
    points: ['Chủ động tương tác với nội dung đang học.', 'Tự kiểm tra mức độ hiểu, thay vì chỉ đọc lại.', 'Kết nối kiến thức với tình huống thực tế.'],
    source: 'Cẩm nang phương pháp học tập', excerpt: 'Ba hoạt động cốt lõi gồm tương tác với nội dung, tự kiểm tra mức độ hiểu và kết nối với thực tiễn.',
  },
  {
    label: 'Tra cứu học vụ', question: 'Mình nên tìm điều kiện dự thi ở đâu?',
    intro: 'Bạn nên tra cứu trong quy chế đào tạo và đề cương môn học do trường hoặc giảng viên cung cấp.',
    points: ['Tìm mục “Điều kiện dự thi” trong tài liệu.', 'Kiểm tra yêu cầu chuyên cần và điểm quá trình.', 'Đối chiếu phiên bản quy chế đang áp dụng cho bạn.'],
    source: 'Hướng dẫn tra cứu học vụ', excerpt: 'Điều kiện dự thi cần được đối chiếu với quy chế đào tạo và đề cương học phần hiện hành của từng trường.',
  },
]

const faqs = [
  ['StudyMind trả lời dựa trên nguồn nào?', 'StudyMind tìm kiếm trong kho tài liệu mà tài khoản của bạn được phép truy cập, sau đó tổng hợp câu trả lời kèm trích dẫn để bạn đối chiếu với tài liệu gốc.'],
  ['Nếu câu hỏi nằm ngoài tài liệu thì sao?', 'Khi không tìm được thông tin phù hợp trong tài liệu, StudyMind sẽ thông báo chưa có đủ căn cứ để trả lời. Bạn có thể hỏi cụ thể hơn hoặc nhờ giảng viên bổ sung tài liệu.'],
  ['Sinh viên và giảng viên sử dụng khác nhau thế nào?', 'Sinh viên có thể hỏi đáp, tra cứu tài liệu và ôn tập. Giảng viên có thể tải lên, quản lý tài liệu môn học và tổ chức lớp học để hỗ trợ sinh viên. Quyền truy cập được áp dụng theo từng vai trò.'],
  ['Tôi cần làm gì để bắt đầu?', 'Chọn “Bắt đầu học” và đăng nhập bằng tài khoản được cấp hoặc Google khi được cấu hình. Với tài liệu môn học, bạn cần tham gia lớp và có quyền truy cập tài liệu tương ứng.'],
]

function Brand({ footer = false }) {
  return <Link to="/" className={`lp-brand${footer ? ' lp-brand--footer' : ''}`} aria-label="StudyMind — Trang chủ">
    <span className="lp-brand-mark"><StudyMindLogo size={28} variant="white" aria-hidden="true" /></span>
    <span>Study<span className="lp-brand-light">Mind</span><span className="lp-brand-period">.</span></span>
  </Link>
}

function ChatPreview() {
  const [selected, setSelected] = useState(0)
  const [showSource, setShowSource] = useState(false)
  const example = examples[selected]
  return <div className="lp-preview-wrap" id="trai-nghiem">
    <div className="lp-orbit lp-orbit--one" aria-hidden="true" />
    <div className="lp-orbit lp-orbit--two" aria-hidden="true" />
    <div className="lp-float-tag lp-float-tag--document"><span><FileTextIcon size={19} /></span> Tài liệu của bạn, tri thức của bạn</div>
    <div className="lp-chat-window">
      <div className="lp-window-bar"><div className="lp-window-dots" aria-hidden="true"><i /><i /><i /></div><span>Góc học tập của bạn</span><SparklesIcon size={16} /></div>
      <div className="lp-chat-top"><span className="lp-mini-mark"><SparklesIcon size={20} /></span><div><strong>Trợ lý StudyMind</strong><span>Hỏi để hiểu. Học để nhớ.</span></div><span className="lp-demo-badge">Bản minh họa</span></div>
      <div className="lp-chat-content" aria-live="polite" aria-atomic="true">
        <div className="lp-user-question">{example.question}</div>
        <div className="lp-answer"><span className="lp-answer-avatar"><SparklesIcon size={17} /></span><div><p>{example.intro}</p><ul>{example.points.map(point => <li key={point}>{point}</li>)}</ul>
          <button className="lp-citation" onClick={() => setShowSource(!showSource)} aria-expanded={showSource} aria-controls="demo-source"><FileTextIcon size={15} /><span>{example.source}</span><span className="lp-citation-count">1</span></button>
          {showSource && <blockquote id="demo-source" className="lp-source-excerpt">{example.excerpt}<small>Nội dung mẫu để minh họa cách trích dẫn.</small></blockquote>}
        </div></div>
      </div>
      <div className="lp-preview-options" aria-label="Chọn câu hỏi minh họa">{examples.map((item, index) => <button key={item.label} aria-pressed={selected === index} onClick={() => { setSelected(index); setShowSource(false) }}>{item.label}</button>)}</div>
      <div className="lp-preview-note"><ShieldIcon size={13} /> Nội dung minh họa, không phải câu trả lời từ kho tài liệu thật.</div>
    </div>
    <div className="lp-float-tag lp-float-tag--source"><span className="lp-source-check"><CheckIcon size={18} /></span><div><strong>Hiểu rõ hơn, có căn cứ hơn.</strong><small>Câu trả lời đi cùng nguồn trích dẫn</small></div></div>
    <span className="lp-drawn-star" aria-hidden="true">✳</span>
  </div>
}

function HomePage() {
  const { isAuthenticated, role } = useAuth()
  const [menuOpen, setMenuOpen] = useState(false)
  const [audience, setAudience] = useState('student')
  const destination = isAuthenticated ? (HOME_BY_ROLE[({ SV: 'student', GV: 'lecturer', OPS: 'admin' })[role] || role] || '/login') : '/login'
  const cta = isAuthenticated ? 'Vào không gian học tập' : 'Bắt đầu học'
  const isStudent = audience === 'student'
  const closeMenu = () => setMenuOpen(false)

  return <div className="lp">
    <a className="lp-skip" href="#noi-dung">Đến nội dung chính</a>
    <header className="lp-header">
      <div className="lp-container lp-header-inner"><Brand />
        <button className="lp-menu-toggle" aria-label={menuOpen ? 'Đóng menu' : 'Mở menu'} aria-expanded={menuOpen} aria-controls="landing-nav" onClick={() => setMenuOpen(!menuOpen)}>{menuOpen ? <XIcon /> : <MenuIcon />}</button>
        <nav id="landing-nav" className={`lp-nav${menuOpen ? ' is-open' : ''}`} aria-label="Điều hướng chính">
          <a href="#tinh-nang" onClick={closeMenu}>Tính năng</a><a href="#cach-hoat-dong" onClick={closeMenu}>Cách hoạt động</a><a href="#danh-cho-ban" onClick={closeMenu}>Dành cho bạn</a><a href="#cau-hoi" onClick={closeMenu}>Câu hỏi thường gặp</a>
          <Link className="lp-nav-login" to={destination} onClick={closeMenu}>{isAuthenticated ? 'Vào ứng dụng' : 'Đăng nhập'}</Link>
        </nav>
      </div>
    </header>

    <main id="noi-dung">
      <section className="lp-hero"><div className="lp-container lp-hero-grid">
        <div className="lp-hero-copy"><div className="lp-eyebrow"><SparklesIcon size={15} /> TRỢ LÝ HỌC TẬP AI CỦA BẠN</div>
          <h1>Bớt tìm kiếm.<br />Hiểu sâu hơn.<br /><span>Học theo cách bạn.</span></h1>
          <p>Biến kho tài liệu thành người bạn đồng hành. Hỏi đáp cùng AI, tìm đúng kiến thức và luôn biết câu trả lời đến từ đâu.</p>
          <div className="lp-hero-actions"><Link className="lp-button lp-button--dark" to={destination}>{cta}<SparklesIcon size={17} /></Link><a className="lp-button lp-button--outline" href="#trai-nghiem"><span className="lp-play" aria-hidden="true">▷</span>Khám phá StudyMind</a></div>
          <div className="lp-hero-reassurance"><span><CheckCircleIcon size={16} /> Có trích dẫn nguồn</span><span><CheckCircleIcon size={16} /> Dành cho học tập</span></div>
        </div>
        <ChatPreview />
      </div></section>

      <div className="lp-principles"><div className="lp-container lp-principles-inner"><p>Một không gian.<br /><strong>Nhiều cách để hiểu hơn.</strong></p><span><BookOpenIcon /> Tài liệu môn học</span><span><SparklesIcon /> Hỏi đáp thông minh</span><span><BookmarkIcon /> Kiến thức đã lưu</span><span><GraduationCapIcon /> Ôn tập chủ động</span></div></div>

      <section className="lp-section" id="tinh-nang"><div className="lp-container">
        <div className="lp-section-heading"><div><span className="lp-kicker">TỪ TÀI LIỆU ĐẾN TRI THỨC</span><h2>Đọc ít lan man.<br />Hiểu đúng trọng tâm.</h2></div><p>Mọi thứ bạn cần để tìm hiểu, kiểm chứng và ghi nhớ kiến thức — trong cùng một không gian học tập.</p></div>
        <div className="lp-features">
          <article className="lp-feature lp-feature--main"><span className="lp-feature-icon"><SparklesIcon size={25} /></span><h3>Một câu hỏi.<br />Mở ra nhiều điều.</h3><p>Đặt câu hỏi tự nhiên, hỏi tiếp theo ngữ cảnh và khám phá nội dung từ tài liệu học tập của bạn.</p><div className="lp-feature-conversation"><span>“Bạn có thể giải thích đơn giản hơn không?”</span><div><SparklesIcon size={18} /><p>Được chứ! Mình sẽ đi từng ý và đưa ra ví dụ để bạn dễ hình dung.</p></div></div><span className="lp-illustration-label">Minh họa hội thoại</span></article>
          <article className="lp-feature lp-feature--source"><span className="lp-feature-icon"><ShieldIcon size={25} /></span><h3>Không chỉ trả lời.<br />Còn chỉ rõ nguồn.</h3><p>Trích dẫn đi cùng câu trả lời, giúp bạn đối chiếu và quay lại đúng tài liệu gốc.</p><div className="lp-source-visual"><FileTextIcon size={25} /><div><strong>Tài liệu gốc</strong><span>Kiểm chứng thông tin dễ dàng</span></div><span className="lp-tick"><CheckIcon size={17} /></span></div></article>
          <article className="lp-feature lp-feature--library"><span className="lp-feature-icon"><BookOpenIcon size={25} /></span><h3>Kiến thức gọn lại.<br />Việc học mở ra.</h3><p>Tra cứu kho tài liệu, lưu câu trả lời hữu ích và tiếp tục những cuộc hội thoại đang dang dở.</p><div className="lp-library-visual" aria-hidden="true"><span className="lp-book lp-book--one">GHI CHÚ</span><span className="lp-book lp-book--two">KIẾN THỨC</span><span className="lp-book lp-book--three">Ý TƯỞNG</span></div></article>
        </div>
      </div></section>

      <section className="lp-section lp-how" id="cach-hoat-dong"><div className="lp-container"><div className="lp-centered"><span className="lp-kicker">BẮT ĐẦU THẬT ĐƠN GIẢN</span><h2>Kiến thức gần bạn hơn,<br />chỉ qua ba bước.</h2></div><div className="lp-steps">
        {[{ icon: BookOpenIcon, title: 'Kết nối với tài liệu', text: 'Truy cập kho tài liệu được chia sẻ. Giảng viên có thể bổ sung tài liệu cho môn học.' }, { icon: SearchIcon, title: 'Hỏi điều bạn muốn hiểu', text: 'Đặt câu hỏi bằng ngôn ngữ tự nhiên, từ một khái niệm đến nội dung cần làm rõ.' }, { icon: CheckCircleIcon, title: 'Hiểu và kiểm chứng', text: 'Đọc câu trả lời, đối chiếu nguồn trích dẫn và lưu lại những kiến thức hữu ích.' }].map(({ icon: Icon, title, text }) => <article key={title} className="lp-step"><span className="lp-step-icon"><Icon size={27} /></span><h3>{title}</h3><p>{text}</p></article>)}
      </div></div></section>

      <section className="lp-section" id="danh-cho-ban"><div className="lp-container lp-audience-grid"><div className="lp-audience-copy"><span className="lp-kicker">CÙNG HỌC, CÙNG TIẾN BỘ</span><h2>Mỗi vai trò.<br />Một người bạn đồng hành.</h2><div className="lp-audience-switch" aria-label="Chọn đối tượng sử dụng"><button aria-pressed={isStudent} onClick={() => setAudience('student')}><GraduationCapIcon size={18} />Sinh viên</button><button aria-pressed={!isStudent} onClick={() => setAudience('lecturer')}><UsersIcon size={18} />Giảng viên</button></div>
        <div className="lp-audience-details" aria-live="polite"><h3>{isStudent ? 'Tự học, nhưng không đơn độc.' : 'Thêm thời gian cho điều bạn muốn truyền đạt.'}</h3><p>{isStudent ? 'Có một nơi để hỏi khi chưa hiểu, tìm khi cần và ôn lại theo nhịp học của chính mình.' : 'Tập trung tài liệu môn học và hỗ trợ sinh viên tìm câu trả lời từ chính nguồn kiến thức bạn chia sẻ.'}</p><ul>{(isStudent ? ['Hỏi đáp từ tài liệu được chia sẻ', 'Lưu kiến thức và nối tiếp hội thoại', 'Ôn tập với flashcard và câu hỏi luyện tập'] : ['Tải lên và quản lý tài liệu môn học', 'Tổ chức lớp học, chia sẻ tài liệu', 'Hỏi đáp trên kho tài liệu của bạn']).map(item => <li key={item}><CheckIcon size={17} />{item}</li>)}</ul></div>
        <Link to={destination} state={{ role: audience }} className="lp-text-link">{isAuthenticated ? 'Tiếp tục học tập' : `Đăng nhập dành cho ${isStudent ? 'sinh viên' : 'giảng viên'}`}</Link>
      </div><div className={`lp-study-scene${isStudent ? '' : ' lp-study-scene--lecturer'}`}>
        <div className="lp-scene-label"><span><SparklesIcon size={17} />KHÔNG GIAN CỦA BẠN</span><small>Giao diện minh họa</small></div>
        <div className="lp-notebook"><div className="lp-notebook-top"><span className="lp-notebook-icon">{isStudent ? <GraduationCapIcon size={29} /> : <UploadCloudIcon size={29} />}</span><BookmarkIcon size={22} /></div><span className="lp-notebook-kicker">{isStudent ? 'MỖI NGÀY MỘT CHÚT' : 'CHIA SẺ ĐỂ LAN TỎA'}</span><h3>{isStudent ? <>Kiến thức mới.<br />Phiên bản tốt hơn.</> : <>Tài liệu của bạn.<br />Cảm hứng cho lớp.</>}</h3><div className="lp-note-lines" aria-hidden="true"><i /><i /><i /></div><div className="lp-notebook-bottom"><BookOpenIcon size={17} /><span>{isStudent ? 'Góc học tập cá nhân' : 'Không gian giảng dạy'}</span></div></div>
        <div className="lp-scene-note"><span><CheckIcon size={18} /></span>{isStudent ? 'Đã lưu thêm một điều hay!' : 'Sẵn sàng chia sẻ kiến thức!'}</div><span className="lp-scene-spark" aria-hidden="true">✳</span>
      </div></div></section>

      <section className="lp-section lp-faq-section" id="cau-hoi"><div className="lp-container lp-faq-grid"><div><span className="lp-kicker">GIẢI ĐÁP TRƯỚC KHI BẮT ĐẦU</span><h2>Bạn hỏi,<br />StudyMind giải đáp.</h2><p>Một vài điều bạn có thể đang thắc mắc.</p></div><div className="lp-faqs">{faqs.map(([question, answer]) => <details key={question}><summary>{question}<PlusIcon size={19} /></summary><p>{answer}</p></details>)}</div></div></section>

      <section className="lp-bottom-cta"><div className="lp-container"><span className="lp-cta-spark" aria-hidden="true">✳</span><span className="lp-kicker">MỘT CÂU HỎI HÔM NAY. MỘT BƯỚC TIẾN NGÀY MAI.</span><h2>Sẵn sàng cho một cách học<br /><em>hiểu sâu hơn?</em></h2><p>Mang theo sự tò mò. Để StudyMind đồng hành cùng bạn.</p><Link to={destination} className="lp-button lp-button--light">{cta}<SparklesIcon size={18} /></Link></div></section>
    </main>
    <footer className="lp-footer"><div className="lp-container"><div className="lp-footer-top"><div><Brand footer /><p>Tri thức có nguồn. Học tập có hướng.</p></div><nav aria-label="Điều hướng cuối trang"><a href="#tinh-nang">Tính năng</a><a href="#danh-cho-ban">Dành cho bạn</a><a href="#cau-hoi">Câu hỏi thường gặp</a><Link to={destination}>{isAuthenticated ? 'Vào ứng dụng' : 'Đăng nhập'}</Link></nav></div><div className="lp-footer-bottom"><span>© {new Date().getFullYear()} StudyMind · C2-App-142</span><span>Được xây dựng cho hành trình học tập của bạn.</span></div></div></footer>
  </div>
}

export default HomePage
