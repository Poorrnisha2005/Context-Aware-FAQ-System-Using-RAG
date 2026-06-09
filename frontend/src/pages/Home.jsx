import FileUpload from "../components/Upload/FileUpload";
import ChatBox from "../components/Chat/ChatBox";

const Home = () => {
    return (
        <div className="app-container">
            <header className="app-header">
                <div className="header-inner">
                    <div className="logo-section">
                        <div className="logo-icon">🧠</div>
                        <div className="logo-text">
                            <h1>DocuMind AI</h1>
                            <span>Context-Aware Document Q&A</span>
                        </div>
                    </div>
                    <div className="header-badge">✨ RAG Powered</div>
                </div>
            </header>

            <main className="main-content">
                <FileUpload />
                <ChatBox />
            </main>
        </div>
    );
};

export default Home;