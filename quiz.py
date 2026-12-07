import customtkinter as ctk
from PIL import Image
import os
import threading
from typing import Literal

import anthropic
from pydantic import BaseModel

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# ------------------ colors ------------------

BLUE = "#006ed6"
DARK_BLUE = "#0062a6"
SKY = "#00a6ff"
ORANGE = "#f97f00"
RUST = "#a93600"
BG = "#EAF6FF"
WHITE = "#FFFFFF"
NAVY = "#06263F"


app = ctk.CTk(className="Quiz")
app.title("Quiz")
app.geometry("600x600")
app.resizable(False, False)                                     # fixed window size
app.configure(fg_color=BG)


# ------------------ quiz data ------------------

quiz = []                                                   # the questions of the current round
question_index = 0
score = 0
old_questions = []                                          # what the ai already asked so it doesn't repeat the same ones


# ------------------ claude ------------------

client = anthropic.Anthropic(timeout=60, max_retries=1)     # BAH!! if my silly billy forgets to load the key again, put it in .bashrc at this point bro
MODEL = "claude-opus-5-5"


# a little form for claude to fill with data
# BaseModel is a pydantic class and it makes sure the data we get from claude fits the form
class Question(BaseModel):
    text: str                                   # the question will be a text
    answer: Literal["true", "false"]            # the answer will only be either true or false

class Quiz(BaseModel):
    questions: list[Question]                   # Quiz will be a list which contains the Question form from above



def ask_claude(topic, amount):                                                 # amount comes from the segmented button and topic comes from the entry box
    prompt = f"""Write {amount} true/false quiz statements about this topic: {topic}
Each one must be a clear fact that is definitely true or definitely false, under 120 characters.
Mix true and false ones in a random order. Write in the same language as the topic."""

    if old_questions:                                                   # to prevent the old questions from showing again
        prompt += "\nDon't repeat any of these:\n" + "\n".join(old_questions)

    response = client.beta.messages.parse(
        model=MODEL,
        max_tokens=16000,
        output_config={"effort": "low"},                                # aka think less and answer faster
        output_format=Quiz,
        messages=[{"role": "user", "content": prompt}],
    )

    # this is in case claude itself refuses to answer on a topic, dont write too extreme topics bruh really :/
    if response.stop_reason == "refusal" or response.parsed_output is None:
        return []



    # what the form gives back as "response.parsed_output" looks like:
    #       -- Quiz(questions=[Question(text="Sharks have bones.", answer="false"), ...])
    #
    # so with this loop, we turn that into a simple tuple list of [(question, answer), (question 2, answer 2), ...]
    question_answers = []
    for q in response.parsed_output.questions[:amount]:                 # "take only the first [:amount] items". This is in case more questions arrive that what we asked, we just filter them the extras out.
        question_answers.append((q.text, q.answer))
    
    return question_answers


# ------------------ functions ------------------

def show_page(page):
    page.tkraise()                                                      # bring this page to the top
    app.focus()                                                         # or Enter would still work in the hidden topic box


def start_quiz(event=None):
    if btn_start.cget("state") == "disabled":                           # if its already loading ignore Enter
        return

    topic = entry_topic.get().strip()

    if not topic:                                                       # CHECK FOR EMPTY INPUT
        lbl_status.configure(text="Please type a topic first!", text_color=RUST)
        return

    if not os.environ.get("ANTHROPIC_API_KEY"):                         # no api key error message
        lbl_status.configure(text="No API key found! Set ANTHROPIC_API_KEY first.", text_color=RUST)
        return

    amount = int(btn_questions.get())                                   # how many questions? segmented button value
    btn_start.configure(state="disabled")
    lbl_status.configure(text="Your questions are coming...", text_color=DARK_BLUE)


    # make a thread to ask claude in the background or else the window freezes while we wait
    result = {"questions": [], "error": ""}         # the result dictionary just holds 2 compartments, one for the question and one for the error in case there is one
    thread = threading.Thread(target=get_questions, args=(topic, amount, result), daemon=True)
    thread.start()

    wait_for_claude(thread, result)



# THREAD: fetch questions, DO NOT TOUCH UI HERE GRAAAHHH!
# this takes the topic of our questions, how many of them we want, and the result dictionary from above in case there are error messages
def get_questions(topic, amount, result):
    try:
        result["questions"] = ask_claude(topic, amount)         # put the questions you'll get from def ask_claude() inside the dictionary
        if not result["questions"]:
            result["error"] = "No questions for that one, try another topic!"
    except anthropic.AuthenticationError:
        result["error"] = "Your API key doesn't work."
    except anthropic.RateLimitError:
        result["error"] = "Too many requests, wait a bit."
    except anthropic.APIConnectionError:
        result["error"] = "Can't reach Claude, check your internet."
    except Exception as e:
        print(e)
        result["error"] = "Something went wrong, try again!"



def wait_for_claude(thread, result):
    global quiz, question_index, score

    if thread.is_alive():
        app.after(100, lambda: wait_for_claude(thread, result))         # if the thread is still running, check again in 0.1 secs
        return

    btn_start.configure(state="normal")                                 # open up the start button

    if result["error"]:                                                 # in case of an error message, display it
        lbl_status.configure(text=result["error"], text_color=RUST)
        return

    lbl_status.configure(text="")                                       # status message stays empty if all is gud
    
    quiz = result["questions"]                                          # finaaallyyy, we got our questions in the question/ answer format inside "quiz"
    for question, answer in quiz:                                       # and then this loop puts the questions in the old_queestions list to avoid them in the next quiz
        old_questions.append(question)
    
    question_index = 0                                                  # reset the questions with each new quiz
    score = 0                                                           # reset the score with each new quiz

    show_question()
    show_page(page_question)



def show_question():
    question, answer = quiz[question_index]
    lbl_question_index.configure(text=f"Question {question_index + 1}/{len(quiz)}")     # ups the counter and displays it alongside the length of the quiz
    lbl_score.configure(text=f"Score: {score}")                                         # displays our score
    lbl_question.configure(text=question)
    lbl_result.configure(text="")

    btn_true.configure(state="normal")
    btn_false.configure(state="normal")
    btn_continue.configure(text="Continue", state="disabled", command=next_question)    # continue button is locked until we answer true/ false



def check(user_answer):
    global score
    question, answer = quiz[question_index]

    # right answer
    if user_answer == answer:
        score = score + 1
        lbl_score.configure(text=f"Score: {score}")
        lbl_result.configure(text="Correct!", text_color=DARK_BLUE)

    # wrong answer
    else:
        lbl_result.configure(text=f"Wrong! It was {answer}.", text_color=RUST)

    btn_true.configure(state="disabled")                                                # locks the true/ false buttons after answering
    btn_false.configure(state="disabled")
    btn_continue.configure(state="normal")                                              # and opens the continue button for the next question



def next_question():
    global question_index
    question_index = question_index + 1

    # if we still got questions left...
    if question_index < len(quiz):
        show_question()

    # otherwise, finished!
    else:
        lbl_question.configure(text=f"Quiz finished!\nYou got {score} out of {len(quiz)}")
        lbl_result.configure(text="")
        btn_continue.configure(text="Play Again", command=lambda: show_page(page_start))




# ------------------ widgets/ UI ------------------

folder = os.path.dirname(os.path.abspath(__file__))                                             # the folder quiz_ui.py is in

img_bg = ctk.CTkImage(Image.open(os.path.join(folder, "images", "bg.png")), size=(600, 600))    # folder path + /images/bg.png to point to the background image

# makes us a page with the same dimensions and background image and places it on the same x and y so that we switch between the two easily
def make_page():
    page = ctk.CTkFrame(app, fg_color=BG, corner_radius=0)
    page.place(x=0, y=0, relwidth=1, relheight=1)                                               # fill the whole window
    lbl_bg = ctk.CTkLabel(page, image=img_bg, text="")                                          # load the background
    lbl_bg.place(x=0, y=0)
    return page


page_start = make_page()
page_question = make_page()


# ------------------ START PAGE ------------------


lbl_title = ctk.CTkLabel(page_start, text="Quiz",
                         font=("Courier", 32, "bold"),
                         text_color=WHITE,
                         fg_color=BLUE,
                         corner_radius=10,
                         width=240,
                         height=60)
lbl_title.pack(pady=(40,10))


lbl_p = ctk.CTkLabel(page_start, text="Pick a topic, answer true or false!",
                     font=("Arial", 16, "italic"),
                     text_color=DARK_BLUE)
lbl_p.pack(pady=(0,20))




tk_card = ctk.CTkFrame(page_start, fg_color=WHITE,
                       border_color=SKY,
                       border_width=2,
                       corner_radius=15)
tk_card.pack()


lbl_topic = ctk.CTkLabel(tk_card, text="What should the quiz be about?",
                         font=("Courier", 16),
                         text_color=NAVY)
lbl_topic.pack(pady=(20,5))


entry_topic = ctk.CTkEntry(tk_card,
                           placeholder_text="e.g. space, history, video games",
                           font=("Arial", 16),
                           text_color=NAVY,
                           fg_color=BG,
                           border_color=SKY,
                           width=400,
                           height=40)
entry_topic.pack(padx=30)
entry_topic.bind("<Return>", start_quiz)


lbl_questions = ctk.CTkLabel(tk_card, text="How many questions?",
                             font=("Courier", 16),
                             text_color=NAVY)
lbl_questions.pack(pady=(20,5))


btn_questions = ctk.CTkSegmentedButton(tk_card,
                                       values=["3", "5", "10"],
                                       font=("Arial", 16, "bold"),
                                       text_color=WHITE,
                                       fg_color=DARK_BLUE,
                                       unselected_color=DARK_BLUE,
                                       unselected_hover_color=BLUE,
                                       selected_color=RUST,
                                       selected_hover_color=RUST,
                                       height=40)
btn_questions.set("3")                                                       # set default value
btn_questions.pack(pady=(0,25))



btn_start = ctk.CTkButton(page_start, text="Start Quiz!",
                          font=("Courier", 20, "bold"),
                          text_color=NAVY,
                          text_color_disabled="#B85E00",
                          fg_color=ORANGE,
                          hover_color="#FF9D3B",
                          width=200,
                          height=50,
                          command=start_quiz)
btn_start.pack(pady=(25,10))


lbl_status = ctk.CTkLabel(page_start, text="",
                          font=("Arial", 14, "bold"))
lbl_status.pack()




# ------------------ QUESTION PAGE ------------------

tk_info = ctk.CTkFrame(page_question, fg_color=BG, width=440, height=40)        # for the question index and the score number
tk_info.pack(pady=(80,10))
tk_info.pack_propagate(False)                                                   # keeps the frame size just like we set it above so that question index and score stay further apart

lbl_question_index = ctk.CTkLabel(tk_info, text="",
                         font=("Courier", 18, "bold"),
                         text_color=DARK_BLUE)
lbl_question_index.pack(side="left")


lbl_score = ctk.CTkLabel(tk_info, text="",
                         font=("Courier", 18, "bold"),
                         text_color=RUST)
lbl_score.pack(side="right")


tk_question_card = ctk.CTkFrame(page_question, fg_color=WHITE,
                                border_color=SKY,
                                border_width=2,
                                corner_radius=15,
                                width=460,
                                height=180)
tk_question_card.pack()
tk_question_card.pack_propagate(False)                                          # keeps the card size we gave above


lbl_question = ctk.CTkLabel(tk_question_card, text="",
                            font=("Arial", 20),
                            text_color=NAVY,
                            wraplength=400)                                     # long questions break into more lines
lbl_question.pack(expand=True, padx=20, pady=10)


tk_answers = ctk.CTkFrame(page_question, fg_color=BG)                           # frame for the true/false buttons
tk_answers.pack(pady=(25,10))

btn_true = ctk.CTkButton(tk_answers, text="True",
                         font=("Courier", 20, "bold"),
                         text_color=WHITE,
                         text_color_disabled="#A9CDF0",
                         fg_color=BLUE,
                         hover_color=DARK_BLUE,
                         width=150,
                         height=50,
                         command=lambda: check("true"))
btn_true.pack(side="left", padx=15)

btn_false = ctk.CTkButton(tk_answers, text="False",
                          font=("Courier", 20, "bold"),
                          text_color=WHITE,
                          text_color_disabled="#E0B8A3",
                          fg_color=RUST,
                          hover_color="#8A2C00",
                          width=150,
                          height=50,
                          command=lambda: check("false"))
btn_false.pack(side="left", padx=15)


lbl_result = ctk.CTkLabel(page_question, text="",
                          font=("Arial", 16, "bold"))
lbl_result.pack(pady=5)


btn_continue = ctk.CTkButton(page_question, text="Continue",
                             font=("Courier", 14, "bold"),
                             text_color=NAVY,
                             text_color_disabled="#B85E00",
                             fg_color=ORANGE,
                             hover_color="#FF9D3B",
                             width=120,
                             height=35,
                             command=next_question)
btn_continue.pack(pady=5)


show_page(page_start)                                                           # first screen


if __name__ == "__main__":
    app.mainloop()
