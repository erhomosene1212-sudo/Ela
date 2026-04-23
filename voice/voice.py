"""
ELA Voice Module
Text-to-speech (ELA speaks to you) and Speech-to-text (you talk to ELA)

Install:  pip install pyttsx3 SpeechRecognition pyaudio
"""

from rich.console import Console

console = Console()

class Voice:
    def __init__(self, rate: int = 175, volume: float = 1.0):
        self.enabled = False
        self.engine = None
        self.recognizer = None
        self._init_tts(rate, volume)

    def _init_tts(self, rate: int, volume: float):
        """Initialize text-to-speech engine"""
        try:
            import pyttsx3
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', rate)
            self.engine.setProperty('volume', volume)

            # Try to use a better voice
            voices = self.engine.getProperty('voices')
            if voices:
                # Prefer female voice for ELA
                for voice in voices:
                    if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                        self.engine.setProperty('voice', voice.id)
                        break

            self.enabled = True
            console.print("[dim green]  ✓ Voice (TTS) ready[/dim green]")
        except ImportError:
            console.print("[dim yellow]  ℹ Voice disabled (pyttsx3 not installed)[/dim yellow]")
            console.print("[dim]    Run: pip install pyttsx3[/dim]")
        except Exception as e:
            console.print(f"[dim yellow]  ℹ Voice disabled: {e}[/dim yellow]")

    def speak(self, text: str):
        """ELA speaks the response"""
        if not self.enabled or not self.engine:
            return

        # Clean text for speech (remove markdown, code blocks)
        import re
        clean = re.sub(r'```[\s\S]*?```', 'Code block ready.', text)
        clean = re.sub(r'[*_`#\[\]()>]', '', clean)
        clean = clean[:500]  # Limit speech length

        try:
            self.engine.say(clean)
            self.engine.runAndWait()
        except Exception:
            pass

    def listen(self) -> str:
        """Listen for voice input and return text"""
        try:
            import speech_recognition as sr
            if not self.recognizer:
                self.recognizer = sr.Recognizer()

            with sr.Microphone() as source:
                console.print("[cyan]  🎤 Listening...[/cyan]")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=10, phrase_time_limit=30)

            console.print("[dim]  Processing speech...[/dim]")
            text = self.recognizer.recognize_google(audio)
            console.print(f"[dim cyan]  You said: {text}[/dim cyan]")
            return text

        except ImportError:
            console.print("[yellow]  SpeechRecognition not installed.[/yellow]")
            console.print("[dim]  Run: pip install SpeechRecognition pyaudio[/dim]")
            return ""
        except Exception as e:
            console.print(f"[dim red]  Voice input error: {e}[/dim red]")
            return ""
