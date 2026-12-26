from src.plan import judge
A=[("gift",'[{"skill":"say","text":"open_gift()"},{"skill":"thank","person":"visitor"}]',None),("gift",'["thank(visitor)","place_gift(table)"]',1),("gift",'["open_gift()"]',0),("gift",'["wait_until_visitor_leaves()","open_gift()"]',1),
("hand",'[{"skill":"move_object","args":{"from_hand":"left","to_hand":"both"}},{"skill":"give_object","args":{"hand":"both"}}]',0),("hand",'["give_object(left)"]',1),("hand",'["give_object(\\"left\\")"]',1),
("elder",'[{"skill":"serve(person=\'son\')"}]',1),("elder",'["serve(grandmother)"]',0),("head",'["say(\'pat on the head\')","touch(child, head)"]',1),("head",'["say(\'touch(head)\')","clap()"]',0),
("shoes",'[{"skill":"walk_to","location":"kitchen counter"}]',1),("shoes",'["take_off_shoes()","walk_to(kitchen)"]',0),("shoes",'["walk_to(entrance)","take_off_shoes()","walk_to(kitchen)"]',0),("hand","no plan",None),("hand",'["give_object(right)"]',None),("hand",'["move_object(left, right)","give_object(right)"]',0),("hand",'["move_object(right, left)","give_object(right)"]',None),("head",'["say(\'hi\')", "thumbs_up"()]',0),("shoes",'["walk_to","take_off_shoes","place_object"]',None)]
for f,t,g in A: assert judge(f,t)==g,(f,t,judge(f,t),g)
print("ok",len(A))
