export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-600 to-slate-900 text-white flex items-center justify-center">
      <div className="text-center max-w-3xl px-4">
        <h1 className="text-5xl font-bold mb-4">AI Ops Copilot</h1>
        <p className="text-xl mb-8">
          Intelligent Monitoring & Debugging Assistant for DevOps Teams
        </p>
        <p className="text-lg text-gray-300 mb-12">
          Analyze logs, detect anomalies, and get AI-powered insights in real-time.
        </p>
        <div className="flex justify-center gap-4">
          <a href="/signup" className="bg-white text-blue-600 px-8 py-3 rounded-lg font-bold hover:bg-gray-100">
            Get Started
          </a>
          <a href="/login" className="border-2 border-white px-8 py-3 rounded-lg font-bold hover:bg-white hover:text-blue-600">
            Login
          </a>
        </div>
      </div>
    </div>
  );
}
