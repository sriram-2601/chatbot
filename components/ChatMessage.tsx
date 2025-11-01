import { Message } from "@/app/page";

interface ChatMessageProps {
  message: Message;
}

export default function ChatMessage({ message }: ChatMessageProps) {
  const isUser = message.sender === "user";

  return (
    <div className={`flex items-start space-x-3 ${isUser ? "flex-row-reverse space-x-reverse" : ""}`}>
      <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center text-sm font-semibold ${
        isUser 
          ? "bg-gradient-to-br from-green-500 to-teal-500 text-white" 
          : "bg-gradient-to-br from-blue-500 to-purple-500 text-white"
      }`}>
        {isUser ? "U" : "AI"}
      </div>
      
      <div className={`flex flex-col max-w-[70%] ${isUser ? "items-end" : "items-start"}`}>
        <div className={`rounded-2xl px-4 py-3 shadow-sm ${
          isUser 
            ? "bg-gradient-to-br from-green-500 to-teal-500 text-white rounded-tr-sm" 
            : "bg-white text-gray-800 border border-gray-100 rounded-tl-sm"
        }`}>
          <p className="text-sm leading-relaxed whitespace-pre-wrap break-words">
            {message.text}
          </p>
        </div>
        
        <span className="text-xs text-gray-500 mt-1 px-1">
          {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </span>
      </div>
    </div>
  );
}
