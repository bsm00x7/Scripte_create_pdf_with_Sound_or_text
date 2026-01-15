import os
import sys
from typing import Optional

import speech_recognition as sr
from fpdf import FPDF

# Fix encoding for Windows CMD
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass


class Pdf:
    def __init__(self):
        self.p = FPDF(format="A4")
        self.p.add_page()
        self.p.set_auto_page_break(auto=True, margin=15)

        # Unicode fonts
        try:
            self.p.add_font("DejaVu", "", "dejavu-sans/DejaVuSans.ttf", uni=True)
            self.p.add_font("DejaVu", "B", "dejavu-sans/DejaVuSans-Bold.ttf", uni=True)
            self.using_dejavu = True
        except Exception as e:
            print("⚠️  WARNING: DejaVu fonts not found. Using default fonts.")
            self.using_dejavu = False

    def set_title(self, text, width=0, align="C", space=5):
        """Add main title"""
        if self.using_dejavu:
            self.p.set_font("DejaVu", "B", 16)
        else:
            self.p.set_font("Arial", "B", 16)
        self.p.cell(width, 10, text, ln=1, align=align)
        self.p.ln(space)

    def add_heading(self, text, space=2):
        """Add heading"""
        if self.using_dejavu:
            self.p.set_font("DejaVu", "B", 14)
        else:
            self.p.set_font("Arial", "B", 14)
        self.p.cell(0, 8, text, ln=1)
        self.p.ln(space)

    def add_subheading(self, text, space=1):
        """Add subheading"""
        if self.using_dejavu:
            self.p.set_font("DejaVu", "B", 12)
        else:
            self.p.set_font("Arial", "B", 12)
        self.p.cell(0, 7, text, ln=1)
        self.p.ln(space)

    def add_text(self, text, space=1):
        """Add paragraph text"""
        if self.using_dejavu:
            self.p.set_font("DejaVu", "", 11)
        else:
            self.p.set_font("Arial", "", 11)
        self.p.multi_cell(0, 6, text)
        self.p.ln(space)

    def add_list(self, items, space=1):
        """Add bulleted list"""
        if self.using_dejavu:
            self.p.set_font("DejaVu", "", 11)
        else:
            self.p.set_font("Arial", "", 11)
        for item in items:
            self.p.multi_cell(0, 6, f"• {item}")
            self.p.ln(space)
        self.p.ln(space)

    def add_page_break(self):
        """Add new page"""
        self.p.add_page()

    def create_output_file(self, filename="Test.pdf", overwrite=False):
        """Save PDF file"""
        try:
            if os.path.exists(filename):
                if overwrite:
                    os.remove(filename)
                else:
                    print(f"❌ ERROR: File '{filename}' already exists.")
                    return False

            self.p.output(filename)
            print(f"\n✅ SUCCESS: PDF created - {filename}")
            return True
        except Exception as e:
            print(f"\n❌ ERROR: Failed to save file - {e}")
            return False


class VoiceInput:
    """Enhanced voice input handler"""

    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone_available = self._check_microphone()
        # Map spoken words to numbers
        self.number_map = {
            "one": 1, "1": 1, "won": 1,
            "two": 2, "2": 2, "to": 2, "too": 2,
            "three": 3, "3": 3, "tree": 3,
            "four": 4, "4": 4, "for": 4,
            "five": 5, "5": 5,
            "six": 6, "6": 6,
            "seven": 7, "7": 7,
            "eight": 8, "8": 8, "ate": 8,
            "nine": 9, "9": 9,
            # Additional alternatives
            "first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5,
            "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9
        }

        # Command aliases
        self.command_map = {
            "title": 1,
            "heading": 2,
            "subheading": 3, "sub heading": 3,
            "text": 4, "paragraph": 4,
            "list": 5, "bullet": 5,
            "page": 6, "new page": 6, "page break": 6,
            "save": 7, "save and exit": 7,
            "exit": 8, "quit": 8,
            "help": 9
        }

    def _check_microphone(self) -> bool:
        """Check if microphone is available"""
        try:
            with sr.Microphone() as source:
                return True
        except Exception as e:
            print(f"⚠️  WARNING: No microphone detected - {e}")
            return False

    def listen(self, prompt: str = "Listening...", timeout: int = 5) -> Optional[str]:
        """Listen for voice input and return transcribed text"""
        if not self.microphone_available:
            print("❌ ERROR: Microphone not available. Please use text input.")
            return None

        try:
            with sr.Microphone() as source:
                print(f"\n🎤 {prompt}")
                print("   (Speak clearly within 5 seconds)")

                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)

                # Listen
                audio_data = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=10)
                print("   Processing... ⏳")

            # Convert speech to text
            text = self.recognizer.recognize_google(audio_data).lower().strip()
            print(f"   You said: '{text}' ✓")
            return text

        except sr.WaitTimeoutError:
            print("   ⏱️  Timeout - No speech detected.")
            return None
        except sr.UnknownValueError:
            print("   ❓ Could not understand audio. Please speak clearly.")
            return None
        except sr.RequestError as e:
            print(f"   ❌ Speech recognition service error: {e}")
            return None
        except Exception as e:
            print(f"   ❌ Error: {e}")
            return None

    def get_menu_choice(self) -> Optional[int]:
        """Get menu choice via voice"""
        text = self.listen("Say a menu option (1-9 or command name)")

        if text is None:
            return None

        # Try to extract number from spoken text
        words = text.split()

        # Check for direct number match
        for word in words:
            if word in self.number_map:
                return self.number_map[word]

        # Check for command aliases
        for phrase, number in self.command_map.items():
            if phrase in text:
                return number

        print(f"   ⚠️  Could not recognize menu option from: '{text}'")
        return None

    def get_text_input(self, prompt: str = "Speak your text") -> Optional[str]:
        """Get text content via voice"""
        text = self.listen(prompt, timeout=10)
        return text if text else None

    def get_yes_no(self, prompt: str) -> Optional[bool]:
        """Get yes/no answer via voice"""
        text = self.listen(f"{prompt} (Say yes or no)")

        if text is None:
            return None

        # Check for affirmative responses
        yes_words = ["yes", "yeah", "yep", "sure", "ok", "okay", "affirmative", "correct", "right"]
        no_words = ["no", "nope", "nah", "negative", "wrong"]

        for word in yes_words:
            if word in text:
                return True

        for word in no_words:
            if word in text:
                return False

        print(f"   ⚠️  Could not recognize yes/no from: '{text}'")
        return None


def print_banner():
    """Print program banner"""
    print("\n" + "=" * 70)
    print("           📄 PDF Creator - Voice & Text Interactive Tool")
    print("=" * 70)


def print_menu():
    """Print main menu"""
    print("\n" + "-" * 70)
    print("📋 MENU:")
    print("-" * 70)
    print("  [1] 📌 Add Title (large, bold)")
    print("  [2] 📝 Add Heading (medium)")
    print("  [3] 📋 Add Subheading (small)")
    print("  [4] 📄 Add Text/Paragraph")
    print("  [5] 🔸 Add Bulleted List")
    print("  [6] 📑 Add Page Break")
    print("  [7] 💾 Save & Exit")
    print("  [8] 🚪 Exit without saving")
    print("  [9] ❓ Help")
    print("-" * 70)


def get_input(prompt, default=None, input_type=str, allow_empty=False):
    """Get user input with validation"""
    while True:
        try:
            if default is not None:
                user_input = input(f"  {prompt} [default: {default}]: ").strip()
            else:
                user_input = input(f"  {prompt}: ").strip()

            if not user_input and default is not None:
                return default

            if not user_input and allow_empty:
                return "" if input_type == str else None

            if not user_input:
                print("  ❌ Cannot be empty. Try again.")
                continue

            if input_type == int:
                return int(user_input)
            elif input_type == float:
                return float(user_input)
            else:
                return user_input

        except ValueError:
            print(f"  ❌ Invalid value. Please enter {input_type.__name__}.")
        except KeyboardInterrupt:
            print("\n\n⚠️  Operation cancelled.")
            return None


def get_yes_no(prompt):
    """Get yes/no answer"""
    while True:
        response = input(f"  {prompt} (Y/N): ").strip().upper()
        if response in ['Y', 'YES', 'N', 'NO']:
            return response in ['Y', 'YES']
        print("  ❌ Please enter Y (yes) or N (no).")


def get_filename():
    """Get filename from user"""
    while True:
        filename = get_input("Enter filename", default="output.pdf")

        if filename is None:
            return None

        if not filename.endswith(".pdf"):
            filename += ".pdf"

        invalid_chars = '<>:"|?*'
        if any(char in filename for char in invalid_chars):
            print(f"  ❌ Filename contains invalid characters: {invalid_chars}")
            continue

        return filename


def show_help():
    """Show help information"""
    print("\n" + "=" * 70)
    print("                         ❓ HELP")
    print("=" * 70)
    print("""
🎯 USAGE TIPS:
  • Press Enter to use default value (if available)
  • Use Ctrl+C to cancel any operation
  • Title = large, bold text (usually centered)
  • Heading = medium text (left aligned)
  • Subheading = smaller text (left aligned)
  • You can add page breaks anytime

🎤 VOICE INPUT TIPS:
  • Speak clearly and at normal pace
  • You can say numbers ("one", "two") or commands ("title", "save")
  • For text input, speak naturally - the system will transcribe it
  • Wait for the "Listening..." prompt before speaking

⚙️ ALIGNMENT OPTIONS:
  • L = Left
  • C = Center
  • R = Right

📏 SPACING:
  • Higher number = more space after element
  • Default values are usually fine

📝 WORKFLOW EXAMPLE:
  1. Add main title for document
  2. Add headings for sections
  3. Add text and lists with voice or keyboard
  4. Add page breaks as needed
  5. Save when finished

🔧 VOICE COMMANDS:
  You can say menu numbers (1-9) or use these commands:
  • "title" → Add title
  • "heading" → Add heading
  • "subheading" → Add subheading
  • "text" or "paragraph" → Add text
  • "list" or "bullet" → Add list
  • "page" or "page break" → New page
  • "save" → Save and exit
  • "exit" or "quit" → Exit without saving
  • "help" → Show this help
""")
    print("=" * 70)
    input("\n  Press Enter to continue...")


def add_title_interactive(pdf, voice: VoiceInput, use_voice: bool):
    """Add title interactively"""
    print("\n  📌 Adding Title")
    print("  " + "-" * 60)

    if use_voice:
        text = voice.get_text_input("Say the title text")
        if text is None:
            return
        print(f"  Title: {text}")

        # Use defaults for voice input to speed up process
        width = 0
        align = "C"
        space = 5

        # Ask if user wants to customize
        customize = voice.get_yes_no("Customize alignment and spacing?")
        if customize:
            # Fall back to text input for these details
            align = get_input("Alignment [L/C/R]", default="C").upper()
            space = get_input("Space after", default=5, input_type=int)
    else:
        text = get_input("Text")
        if text is None:
            return

        width = get_input("Width (0=full width)", default=0, input_type=int)
        if width is None:
            return

        align = get_input("Alignment [L/C/R]", default="C").upper()
        if align is None:
            return

        if align not in ["L", "C", "R"]:
            print("  ⚠️  Invalid alignment, using C")
            align = "C"

        space = get_input("Space after", default=5, input_type=int)
        if space is None:
            return

    pdf.set_title(text, width=width, align=align, space=space)
    print("  ✅ Title added!")


def add_heading_interactive(pdf, voice: VoiceInput, use_voice: bool):
    """Add heading interactively"""
    print("\n  📝 Adding Heading")
    print("  " + "-" * 60)

    if use_voice:
        text = voice.get_text_input("Say the heading text")
        if text is None:
            return
        print(f"  Heading: {text}")
        space = 2  # Default
    else:
        text = get_input("Text")
        if text is None:
            return

        space = get_input("Space after", default=2, input_type=int)
        if space is None:
            return

    pdf.add_heading(text, space=space)
    print("  ✅ Heading added!")


def add_subheading_interactive(pdf, voice: VoiceInput, use_voice: bool):
    """Add subheading interactively"""
    print("\n  📋 Adding Subheading")
    print("  " + "-" * 60)

    if use_voice:
        text = voice.get_text_input("Say the subheading text")
        if text is None:
            return
        print(f"  Subheading: {text}")
        space = 1  # Default
    else:
        text = get_input("Text")
        if text is None:
            return

        space = get_input("Space after", default=1, input_type=int)
        if space is None:
            return

    pdf.add_subheading(text, space=space)
    print("  ✅ Subheading added!")


def add_text_interactive(pdf, voice: VoiceInput, use_voice: bool):
    """Add text interactively"""
    print("\n  📄 Adding Text")
    print("  " + "-" * 60)

    if use_voice:
        print("  💡 TIP: Speak your paragraph. You can add multiple sentences.")
        text = voice.get_text_input("Say your text (up to 10 seconds)")
        if text is None:
            return
        print(f"  Text: {text}")

        # Ask if user wants to add more
        add_more = voice.get_yes_no("Add more text to this paragraph?")
        if add_more:
            print("  📝 Type additional text (type 'END' on new line to finish):")
            additional_lines = []
            while True:
                line = input("  > ")
                if line.strip().upper() == "END":
                    break
                additional_lines.append(line)
            if additional_lines:
                text = text + " " + "\n".join(additional_lines)

        space = 1  # Default
    else:
        print("  💡 TIP: Type multiple lines. Enter 'END' on new line to finish.")
        lines = []
        while True:
            line = input("  > ")
            if line.strip().upper() == "END":
                break
            lines.append(line)

        if not lines:
            print("  ⚠️  No text entered.")
            return

        text = "\n".join(lines)
        space = get_input("Space after", default=1, input_type=int)
        if space is None:
            return

    pdf.add_text(text, space=space)
    print("  ✅ Text added!")


def add_list_interactive(pdf, voice: VoiceInput, use_voice: bool):
    """Add list interactively"""
    print("\n  🔸 Adding Bulleted List")
    print("  " + "-" * 60)

    items = []

    if use_voice:
        print("  💡 TIP: Say each item one at a time.")
        counter = 1
        while True:
            print(f"\n  Item {counter}:")
            item = voice.get_text_input(f"Say item {counter} (or say 'done' to finish)")

            if item is None:
                break

            # Check if user said done/finish
            if any(word in item.lower() for word in ["done", "finish", "complete", "end", "stop"]):
                break

            if item.strip():
                items.append(item.strip())
                print(f"  ✓ Added: {item}")
                counter += 1

            # Safety limit
            if counter > 20:
                print("  ⚠️  Maximum 20 items reached.")
                break
    else:
        print("  💡 TIP: Enter items one by one. Type 'DONE' to finish.")
        counter = 1
        while True:
            item = input(f"  [{counter}] ")
            if item.strip().upper() == "DONE":
                break
            if item.strip():
                items.append(item.strip())
                counter += 1

    if not items:
        print("  ⚠️  No items entered.")
        return

    space = 1 if use_voice else get_input("Space between items", default=1, input_type=int)
    if space is None and not use_voice:
        return

    pdf.add_list(items, space=space)
    print(f"  ✅ List added! ({len(items)} items)")


def main():
    """Main program"""
    try:
        print_banner()

        # Initialize voice input
        voice = VoiceInput()

        # Create PDF object
        pdf = Pdf()

        # Get filename
        filename = get_filename()
        if filename is None:
            print("\n⚠️  Program cancelled.")
            return

        # Check if file exists
        overwrite = True
        if os.path.exists(filename):
            print(f"\n  ⚠️  WARNING: File '{filename}' already exists.")
            overwrite = get_yes_no("Do you want to replace it?")
            if not overwrite:
                print("\n  💡 TIP: You can change filename or delete existing file manually.")

        print(f"\n  ℹ️  Filename: {filename}")
        print("  ℹ️  You can start adding content now!")

        if voice.microphone_available:
            print("  🎤 Voice input is available!")
        else:
            print("  ⚠️  Voice input unavailable - using text input only")

        # Main loop
        content_added = False

        while True:
            # Determine input mode
            use_voice = False

            if voice.microphone_available:
                print("\n" + "=" * 70)
                mode_choice = get_input("Input mode: (1) Voice or (2) Text", default=2, input_type=int)

                if mode_choice is None:
                    if get_yes_no("\nDo you want to exit?"):
                        print("\n👋 Goodbye!")
                        return
                    continue

                use_voice = (mode_choice == 1)

            # Get menu choice
            choice = None

            if use_voice:
                choice = voice.get_menu_choice()
                if choice is None:
                    print("  ⚠️  Voice input failed. Try again or switch to text mode.")
                    continue
            else:
                print_menu()
                choice = get_input("Choose option (1-9)", input_type=int, allow_empty=False)
                if choice is None:
                    if get_yes_no("\nDo you want to exit?"):
                        print("\n👋 Goodbye!")
                        return
                    continue

            # Process the choice
            if choice == 1:
                add_title_interactive(pdf, voice, use_voice)
                content_added = True

            elif choice == 2:
                add_heading_interactive(pdf, voice, use_voice)
                content_added = True

            elif choice == 3:
                add_subheading_interactive(pdf, voice, use_voice)
                content_added = True

            elif choice == 4:
                add_text_interactive(pdf, voice, use_voice)
                content_added = True

            elif choice == 5:
                add_list_interactive(pdf, voice, use_voice)
                content_added = True

            elif choice == 6:
                pdf.add_page_break()
                print("\n  ✅ New page added!")
                content_added = True

            elif choice == 7:
                if not content_added:
                    print("\n  ⚠️  WARNING: No content added to file.")
                    save_empty = get_yes_no("Save empty file?") if not use_voice else voice.get_yes_no(
                        "Save empty file?")
                    if not save_empty:
                        continue

                print("\n  💾 Saving file...")
                if pdf.create_output_file(filename, overwrite=overwrite):
                    print("\n  🎉 Done! Thanks for using PDF Creator.")
                    break
                else:
                    print("\n  ❌ Failed to save file.")
                    retry = get_yes_no("Try again?") if not use_voice else voice.get_yes_no("Try again?")
                    if not retry:
                        break

            elif choice == 8:
                if content_added:
                    exit_confirm = get_yes_no(
                        "\nYou have unsaved changes. Exit anyway?") if not use_voice else voice.get_yes_no(
                        "You have unsaved changes. Exit anyway?")
                    if not exit_confirm:
                        continue
                print("\n  🚪 Exited without saving.")
                break

            elif choice == 9:
                show_help()

            else:
                print("\n  ❌ Invalid option. Choose 1-9.")

    except KeyboardInterrupt:
        print("\n\n⚠️  Program stopped by user.")
        print("  👋 Goodbye!")

    except Exception as e:
        print(f"\n❌ ERROR: Unexpected error - {e}")
        print("  Please try again or report the issue.")


if __name__ == "__main__":
    main()
