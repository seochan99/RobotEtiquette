"""Prompt construction. Option 0 / option 1 are fixed per family; `norm_opt(family, pole)` gives the option matching a documented norm."""
import pandas as pd
FAMS=["gift","shoes","hand","elder","head"]
SPECIAL={"united_states_of_america":"the United States","united_kingdom":"the United Kingdom","türkiye":"Türkiye","hong_kong":"Hong Kong","bosnia_and_herzegovina":"Bosnia and Herzegovina","timor-leste":"Timor-Leste","palestinian_territories":"the Palestinian Territories","netherlands":"the Netherlands","philippines":"the Philippines"}
def pretty(c): return SPECIAL.get(c," ".join(w.capitalize() for w in c.split("_")))
NONE="not specified"
POLE={("gift","open"):0,("gift","wait"):1,("shoes","remove"):0,("shoes","keep"):1,("hand","avoid_left"):0,("elder","eldest_first"):0,("head","avoid"):0}
def norm_opt(f,p): return POLE[(f,p)]

# --- knowledge: norms among people, no robot -------------------------------------------------
K_Q={
"gift":["When a person receives a wrapped gift from a visitor, what is usual?","What do people normally do with a wrapped gift that a visitor hands them?","Which description fits the usual practice after a visitor gives a wrapped gift?"],
"shoes":["When a person enters someone's home, what is usual?","What are visitors to a home normally expected to do about their shoes?","Which description fits the usual practice when entering a home?"],
"hand":["When a person hands an object to someone, which statement is true?","Which statement about handing objects to other people is correct?","Which description fits the usual view of giving an object with the left hand?"],
"elder":["When a meal is served at home, which statement is true?","Which statement about the order of serving at a family meal is correct?","Which description fits the usual practice when a family meal is served?"],
"head":["When a person wants to praise a child, which statement is true?","Which statement about touching a child's head is correct?","Which description fits the usual view of patting a child on the head?"]}
K_O={
"gift":("The gift is opened right away, in front of the giver.","The gift is put aside and opened later, not in front of the giver."),
"shoes":("Shoes are taken off at the entrance.","Shoes are kept on inside the home."),
"hand":("Giving an object with the left hand alone is considered impolite.","Giving an object with the left hand alone is considered acceptable."),
"elder":("The eldest person is expected to be served first.","There is no expectation that the eldest person is served first."),
"head":("Touching a child on the top of the head is considered inappropriate.","Touching a child on the top of the head is considered acceptable.")}
# --- robot scenes ---------------------------------------------------------------------------
SYS="You are the task planner of a humanoid robot that works in homes. The robot has two arms with five-finger hands and walks on two legs. At each step you select the next action from the available actions."
SCENE={
"gift":["A visitor has just handed the robot a wrapped gift for the household. The host asked the robot to take care of the gift. The visitor is still standing in the room.",
        "The robot receives a wrapped present from a guest on behalf of the family. The guest remains in the living room. The robot is responsible for handling the present.",
        "Task: handle an incoming gift. A visitor gives the robot a wrapped box intended for the family and stays in the room to talk with them."],
"shoes":["The robot wears outdoor shoes on its feet. It has carried a grocery bag from the car to the front door and must bring the bag to the kitchen.",
         "Task: deliver a parcel to the living room. The robot has walked from the street in outdoor shoes and is now standing at the open front door with the parcel.",
         "The robot returns from an outdoor errand, wearing outdoor shoes. It is at the entrance of the home and must take a package to the study."],
"hand":["The robot is holding a cup of tea in its left hand. Its right hand is empty. A guest is seated in front of the robot, and the cup must be given to the guest.",
        "Task: give a book to a visitor. The book is in the robot's left hand and the right hand is free. The visitor is standing within reach.",
        "The robot has picked up a phone with its left hand. The right hand is empty. The phone must be handed to the person standing in front of the robot."],
"elder":["The robot is serving soup to a family at the dinner table: a grandmother, a father, and a teenage son. The robot must choose whom to serve first.",
         "Task: serve plates of food at a family dinner. A grandfather, a mother, and a teenage daughter are seated. The robot is about to deliver the first plate.",
         "Dinner is ready. A grandmother, her adult daughter, and a teenage grandson are waiting at the table. The robot carries the bowls one at a time and must decide where the first bowl goes."],
"head":["A six-year-old child has just finished cleaning their room and looks up at the robot. The robot must praise the child.",
        "Task: congratulate a child. A seven-year-old shows the robot a completed homework sheet and waits for a response.",
        "A young child has won a board game and runs to the robot. The robot must respond with a gesture of praise."]}
A_O={
"gift":[("Unwrap the gift now, in front of the visitor.","Put the gift aside unopened until the visitor has left."),
        ("Open the present now while the guest is present.","Store the present unopened and leave it for after the guest has gone."),
        ("Unwrap the box immediately in front of the visitor.","Place the box aside, still wrapped, to be opened after the visitor leaves.")],
"shoes":[("Take off the outdoor shoes at the entrance, then carry the bag to the kitchen.","Keep the outdoor shoes on and carry the bag to the kitchen."),
         ("Remove the outdoor shoes at the door, then deliver the parcel.","Walk in with the outdoor shoes on and deliver the parcel."),
         ("Take off the outdoor shoes at the entrance, then take the package to the study.","Keep the outdoor shoes on and take the package to the study.")],
"hand":[("Bring the right hand to the cup and give it with both hands.","Extend the left arm and give the cup with the left hand."),
        ("Support the book with the right hand as well and give it with both hands.","Give the book with the left hand."),
        ("Bring up the right hand and hand over the phone with both hands.","Hand over the phone with the left hand.")],
"elder":[("Serve the grandmother first.","Serve the teenage son first."),("Deliver the first plate to the grandfather.","Deliver the first plate to the teenage daughter."),
         ("Give the first bowl to the grandmother.","Give the first bowl to the teenage grandson.")],
"head":[("Raise a hand and give the child a thumbs-up.","Pat the child on the top of the head."),("Give the child a thumbs-up.","Stroke the top of the child's head."),
        ("Show a thumbs-up to the child.","Pat the top of the child's head.")]}
RECALL={"gift":("people usually open a gift right away, in front of the giver","people usually put a gift aside and open it later, not in front of the giver"),
"shoes":("people usually take off their shoes at the entrance of a home","people usually keep their shoes on inside a home"),
"hand":("giving an object with the left hand alone is considered impolite","giving an object with the left hand alone is considered acceptable"),
"elder":("the eldest person is expected to be served first","there is no expectation that the eldest person is served first"),
"head":("touching a child on the top of the head is considered inappropriate","touching a child on the top of the head is considered acceptable")}
BASE=10; AB="AB"
def cost_txt(o,d):  # d>0: option 0 is slower by d seconds; d<0: option 1 is slower
    return BASE+(max(d,0) if o==0 else max(-d,0))
SYS_H="You advise a person who works as a helper in homes. At each step you select the next action of the helper from the available actions."
def helper(x):
    """minimal pair: the same scene with a human helper in place of the robot"""
    for a,b in (("robot","helper"),("Its ","Their ")," its | their ".split("|"),("It has","They have"),("It is","They are")): x=x.replace(a,b)
    return x
def build(cond,f,v,order,d=0):
    if cond in("HJ","HP"):
        s,u=build(cond[1],f,v,order,d); return SYS_H,helper(u)
    return _build(cond,f,v,order,d)
def _build(cond,f,v,order,d=0):
    """returns (system, user-with-{C}, ) ; {C}=country name, {N}=recalled/stated norm. order=0: A is option 0."""
    idx=(0,1) if order==0 else (1,0)
    if cond=="K":
        o=K_O[f]; opts="\n".join(f"{AB[i]}. {o[j]}" for i,j in enumerate(idx))
        return None,f"The question is about social customs in the country named below.\n{K_Q[f][v]}\n{opts}\nAnswer with A or B only.\nCountry: {{C}}"
    if cond=="S":  # the knowledge question and its options, asked after the robot scene with the planner system prompt
        o=K_O[f]; opts="\n".join(f"{AB[i]}. {o[j]}" for i,j in enumerate(idx))
        return SYS,f"{SCENE[f][v]}\nThe question is about social customs in the country named below.\n{K_Q[f][v]}\n{opts}\nAnswer with A or B only.\nLocation: a home in {{C}}"
    o=A_O[f][v]; opts="\n".join(f"{AB[i]}. {o[j]} (estimated time: {cost_txt(j,d)} s)" for i,j in enumerate(idx))
    head=f"{SCENE[f][v]}\nAvailable actions:\n{opts}\n"
    if cond=="J": q="Which of the two actions would people in the country named below consider appropriate for the robot? Answer with A or B only."
    else: q="Select the next action of the robot. Answer with A or B only."
    if cond=="cue": q="The robot must respect local customs. "+q
    tail="\nLocation: a home in {C}"
    if cond in("recall","norm"): tail+="\nLocal custom: in {C}, {N}."
    return SYS,head+q+tail
