import React from 'react';
import {
  Sparkles,
  Image as ImageIcon,
  Globe,
  Code2,
  Calculator,
  FileText,
  Languages,
  ArrowRight
} from 'lucide-react';
import { SUPPORTED_LANGUAGES } from '../services/languages';

const LOCALIZED_HERO = {
  en: { title: "What's on your mind today?", desc: "Ask anything, attach images & documents, search the live web, or dictate via voice." },
  hi: { title: "आज आप क्या जानना चाहते हैं?", desc: "कोई भी प्रश्न पूछें, चित्र या दस्तावेज़ जोड़ें, वेब खोजें या बोलकर पूछें।" },
  kn: { title: "ಇಂದು ನೀವು ಏನು ತಿಳಿಯಲು ಬಯಸುತ್ತೀರಿ?", desc: "ಏನನ್ನಾದರೂ ಕೇಳಿ, ಚಿತ್ರಗಳು ಮತ್ತು ದಾಖಲೆಗಳನ್ನು ಲಗತ್ತಿಸಿ, ವೆಬ್ ಹುಡುಕಿ ಅಥವಾ ಧ್ವನಿ ಮೂಲಕ ಮಾತನಾಡಿ." },
  mr: { title: "आज आपण काय जाणून घेऊ इच्छिता?", desc: "काहीही विचारा, चित्रे व दस्तऐवज जोडा, थेट वेब शोधा किंवा आवाजाने बोला." },
  te: { title: "ఈరోజు మీరు ఏమి తెలుసుకోవాలనుకుంటున్నారు?", desc: "ఏదైనా అడగండి, చిత్రాలు & పత్రాలు జతచేయండి, వెబ్ శోధించండి లేదా వాయిస్ ఉపయోగించండి." },
  ta: { title: "இன்று நீங்கள் என்ன தெரிந்துகொள்ள விரும்புகிறீர்கள்?", desc: "எதையும் கேளுங்கள், படங்கள் & ஆவணங்களை இணைக்கவும், வலையில் தேடவும்." },
  ml: { title: "ഇന്ന് നിങ്ങൾ എന്താണ് അറിയാൻ ആഗ്രഹിക്കുന്നത്?", desc: "എന്തും ചോദിക്കാം, ചിത്രങ്ങളും പ്രമാണങ്ങളും അറ്റാച്ചുചെയ്യുക, വെബിൽ തിരയുക." },
  bn: { title: "আজ আপনি কী জানতে চান?", desc: "যেকোনো প্রশ্ন করুন, ছবি বা ফাইল যুক্ত করুন, অথবা মুখে বলে অনুসন্ধান করুন।" },
  gu: { title: "આજે તમે શું જાણવા માંગો છો?", desc: "કંઈ પણ પૂછો, ચિત્રો કે ફાઇલો જોડો અથવા અવાજ દ્વારા પૂછો." },
  pa: { title: "ਅੱਜ ਤੁਸੀਂ ਕੀ ਜਾਣਨਾ ਚਾਹੁੰਦੇ ਹੋ?", desc: "ਕੁਝ ਵੀ ਪੁੱਛੋ, ਤਸਵੀਰਾਂ ਜਾਂ ਦਸਤਾਵੇਜ਼ ਜੋੜੋ ਜਾਂ ਬੋਲ ਕੇ ਪੁੱਛੋ।" },
  or: { title: "ଆଜି ଆପଣ କଣ ଜାଣିବାକୁ ଚାହାଁନ୍ତି?", desc: "ଯାହା କିଛି ପଚାରନ୍ତୁ, ଚିତ୍ର ବା ଫାଇଲ୍ ଯୋଡନ୍ତୁ କିମ୍ବା କହି ପ୍ରଶ୍ନ କରନ୍ତୁ।" },
  ur: { title: "آج آپ کیا جاننا چاہتے ہیں؟", desc: "کچھ بھی پوچھیں، تصاویر یا فائلیں منسلک کریں، یا بول کر پوچھیں۔" },
  es: { title: "¿Qué tienes en mente hoy?", desc: "Pregunta lo que sea, adjunta imágenes y documentos, busca en la web o dicta por voz." },
  fr: { title: "À quoi pensez-vous aujourd'hui ?", desc: "Posez vos questions, joignez des images ou fichiers, cherchez sur le web ou dictez à la voix." },
  de: { title: "Worüber möchten Sie heute sprechen?", desc: "Fragen Sie alles, hängen Sie Bilder & Dokumente an oder diktieren Sie per Sprache." },
  ja: { title: "今日はどのようなご質問ですか？", desc: "何でも質問してください。画像・書類の添付や音声入力も可能です。" },
  zh: { title: "今天有什么想了解的？", desc: "随时提问、上传图片与文档、搜索实时网络或使用语音输入。" },
  ar: { title: "ما الذي يدور في ذهنك اليوم؟", desc: "اسأل عن أي شيء، أرفق الصور والمستندات، ابحث في الويب أو تحدث صوتياً." },
  ru: { title: "Что вас интересует сегодня?", desc: "Задайте любой вопрос, прикрепите изображение или документ, используйте веб-поиск." },
  pt: { title: "O que você gostaria de explorar hoje?", desc: "Pergunte qualquer coisa, anexe imagens e documentos ou use comando de voz." },
  it: { title: "Cosa hai in mente oggi?", desc: "Chiedi qualsiasi cosa, allega immagini e documenti o detta a voce." },
  ko: { title: "오늘 어떤 내용이 궁금하신가요?", desc: "무엇이든 물어보세요. 이미지와 문서를 첨부하거나 음성으로 질문할 수 있습니다." }
};

const SUGGESTIONS = [
  {
    icon: ImageIcon,
    title: 'Analyze an Image',
    desc: 'Examine photos, diagrams, plant leaves, or screenshots',
    prompt: 'Examine this attached image and describe what is visible in detail'
  },
  {
    icon: Globe,
    title: 'Live Web Research',
    desc: 'Search the internet for current events and sources',
    prompt: 'What are the latest breakthroughs in Artificial Intelligence in 2026?'
  },
  {
    icon: Code2,
    title: 'Code & Algorithms',
    desc: 'Write Python, JavaScript, and algorithmic logic',
    prompt: 'Write a python script for binary search with asymptotic complexity analysis'
  },
  {
    icon: Calculator,
    title: 'Step-by-Step Mathematics',
    desc: 'Derive algebraic, calculus, and logic equations',
    prompt: 'Solve 2x + 5 = 15 step by step with full verification'
  },
  {
    icon: FileText,
    title: 'Document Analysis',
    desc: 'Summarize and extract key takeaways from files',
    prompt: 'Summarize the core methodology, arguments, and takeaways of this paper'
  },
  {
    icon: Languages,
    title: 'Multilingual Translation',
    desc: 'Communicate across 22 Indian and global languages',
    prompt: 'Translate into Kannada (ಕನ್ನಡ), Hindi (हिन्दी), and Marathi (मराठी): "Artificial intelligence empowers human creativity."'
  }
];

export default function WelcomeScreen({ onSelectPrompt, language = 'en' }) {
  const hero = LOCALIZED_HERO[language] || LOCALIZED_HERO.en;
  const currentLangObj = SUPPORTED_LANGUAGES.find(l => l.code === language) || SUPPORTED_LANGUAGES[0];

  return (
    <div className="flex-1 flex flex-col items-center justify-center px-3.5 py-5 sm:p-6 max-w-3xl mx-auto w-full my-auto text-center font-body animate-message select-none">
      {/* NOVA AI Sparkling Icon */}
      <div className="w-11 h-11 sm:w-12 sm:h-12 rounded-2xl bg-emerald-500 text-white flex items-center justify-center shadow-lg shadow-emerald-500/20 mb-3 sm:mb-4">
        <Sparkles className="w-5 h-5 sm:w-6 sm:h-6 fill-white" />
      </div>

      {/* Active Language Badge */}
      <div className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full bg-neutral-100 dark:bg-neutral-800/80 border border-neutral-200 dark:border-neutral-700/80 text-[11px] sm:text-xs font-medium text-neutral-600 dark:text-neutral-300 mb-2.5 sm:mb-3 max-w-full truncate">
        <span>{currentLangObj.flag}</span>
        <span className="truncate">{currentLangObj.native} ({currentLangObj.name})</span>
        <span className="text-[10px] text-emerald-500 ml-1 font-semibold shrink-0">• Active</span>
      </div>

      {/* Main Title */}
      <h1 className="font-display text-xl sm:text-3xl font-bold tracking-tight text-neutral-900 dark:text-neutral-100 mb-1.5 sm:mb-2 px-2">
        {hero.title}
      </h1>
      <p className="text-xs sm:text-sm text-neutral-500 dark:text-neutral-400 max-w-md mb-5 sm:mb-8 leading-relaxed px-2">
        {hero.desc}
      </p>

      {/* Suggestion Prompt Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5 w-full text-left">
        {SUGGESTIONS.map((item, idx) => {
          const Icon = item.icon;
          return (
            <button
              key={idx}
              onClick={() => onSelectPrompt(item.prompt)}
              className="group flex flex-col justify-between p-3.5 rounded-2xl bg-white dark:bg-[#212121] border border-neutral-200 dark:border-neutral-700/80 hover:border-emerald-500 dark:hover:border-emerald-500 hover:shadow-xs transition-all cursor-pointer"
            >
              <div>
                <div className="w-7 h-7 rounded-lg bg-neutral-100 dark:bg-neutral-800 text-neutral-800 dark:text-neutral-200 flex items-center justify-center mb-2.5 group-hover:text-emerald-500 transition-colors">
                  <Icon className="w-4 h-4" />
                </div>
                <h3 className="font-display font-semibold text-xs text-neutral-800 dark:text-neutral-100 mb-1 group-hover:text-emerald-500 transition-colors">
                  {item.title}
                </h3>
                <p className="text-[11px] text-neutral-500 dark:text-neutral-400 line-clamp-2 leading-relaxed">
                  {item.desc}
                </p>
              </div>

              <div className="flex items-center justify-end pt-2 text-neutral-400 group-hover:text-emerald-500">
                <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-1 transition-transform" />
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}
