"""All GEOG 115 rubric wording. Canvas and the course website both use this file.
Row: name, points, levels (Strong to Missing), and an optional note with what is required."""
LEVELS = ['Strong', 'Solid', 'Developing', 'Beginning', 'Missing']
POINTS = {2: [2, 1.75, 1, 0.5, 0], 3: [3, 2.5, 2, 1, 0], 4: [4, 3.5, 2.5, 1, 0], 5: [5, 4.25, 3, 1.5, 0]}


def row(name, points, levels, note='', missing='Nothing was turned in for this row.'):
    assert len(levels) == 4, name
    return {'name': name, 'points': points, 'note': note, 'levels': levels + [missing]}


def project_rows(required, writing, third=None):
    """The three rows the in-class projects share, 8 points. Group projects get one score for everyone."""
    return [
        row('Required Work', 3, [
            'Every required piece is there and correct, and your choices fit the goal of the project.',
            'Every required piece is there, with a small error that does not change the result.',
            'One required piece is missing, or an error changes the result.',
            'Several required pieces are missing or wrong.'], 'Required: ' + required),
        row('Design', 3, [
            'A viewer can see your main point quickly, because the colors, symbols, sizes and labels draw attention to it.',
            'The main point is clear, with one or two things to fix, such as an unclear label or a crowded area.',
            'The viewer has to work to find the main point.',
            'The main point cannot be seen, or the design looks unfinished.']),
        third or row('Writing That Shows Understanding', 2, [
            'You name specific places or results and explain what they mean for the goal.',
            'The writing is correct, but one result or choice is stated without explaining it.',
            'The writing mostly describes what the work looks like, or one explanation is wrong.',
            'There are only a few words of explanation.'], 'Required: ' + writing),
    ]


def explanation(question, solo=False):
    """The individual, handwritten row, 2 points. It has its own column in Canvas."""
    return [row('Your Own Explanation', 2, [
        'Your answer is specific to ' + ('your map' if solo else 'what your group made') + ' and gives a clear reason.',
        'Your answer is specific, but the reason is brief.',
        'Your answer is general and could fit any ' + ('map' if solo else 'group') + '.',
        'Your answer does not match ' + ('your map' if solo else 'what your group made') + '.'],
        'Individual and handwritten before you leave class. ' + question,
        'You did not turn in an answer, so you earn a 0 for the whole project.')]


def challenge(name):
    return row(name, 3, [
        'The map shows the correct result of every step.',
        'Every step is finished, with a small error that does not change the result.',
        'One step is missing, or an error changes the result.',
        'Most steps are missing.'])


RUBRICS = {
    'maps_in_the_wild': {'title': 'Maps in the Wild Rubric', 'rows': [
        row('Three Maps', 2, [
            'You include three different types of maps, each captured when you used it and clear enough to read.',
            'You include three different types, but one image is hard to read or was captured later.',
            'You include only two different types of maps.',
            'You include only one map.']),
        row('Why You Used Each Map', 3, [
            'For all three maps, you explain what you needed and how well the map met that need.',
            'You explain what you needed for all three maps, but how well one of them worked is only mentioned.',
            'One map has no purpose, or you say the maps worked without saying why.',
            'Two or more maps have no purpose.']),
        row('Design Choices', 5, [
            'For all three maps, you name specific choices, such as symbols, color, labels or scale, and explain how each one made the map easier or harder to use.',
            'You name specific choices for all three maps, but one or two are named without explaining their effect.',
            'One map has no design choices, or the writing mostly describes what the maps look like.',
            'Two or more maps have no design choices, or the comments could describe almost any map.']),
    ]},
    'map_of_chapel_hill': {'title': 'Designing a Map Through History Rubric', 'rows': [
        row('Historical Style', 3, [
            'Your lines, symbols, lettering and colors closely follow your model.',
            'Your map follows the model, but one visual choice looks modern or comes from a different tradition.',
            'Only one or two details come from the model.',
            'It is hard to tell which historical map you used.'],
            'Required: a specific historical map from class as your model.'),
        row('How Your Map Organizes Space', 3, [
            'What you center, enlarge, simplify or leave out follows the way your model understood space.',
            'The map follows the model’s understanding of space, with one choice that does not fit.',
            'The map has the style of the model but is organized like a modern map.',
            'The organization of the map has no connection to the model.']),
        row('Finished Map of Chapel Hill', 2, [
            'The map is complete, its labels or symbols can be read, and a reader can recognize places in Chapel Hill.',
            'The map is complete, with one or two parts that are hard to read or recognize.',
            'Part of the map is unfinished, or few places can be recognized.',
            'The map is a rough sketch.'], 'Required: drawn by hand.'),
        row('Reflection on Your Design', 2, [
            'You explain why you chose the style and what your main design decisions show about how the tradition understood space.',
            'You explain the style and your decisions, but one decision is not connected to the tradition.',
            'You describe your map without explaining what your decisions show.',
            'The explanation is very short or misunderstands the tradition.']),
        row('Comparison With Scientific Mapping', 2, [
            'You use specific details from your map to explain how it differs from a scientific map today.',
            'The comparison is correct, but it uses only one detail from your map.',
            'The comparison is general and could fit any historical map.',
            'The comparison is only mentioned, or it is wrong.']),
    ]},
    'ebird': {'title': 'eBird Rubric', 'rows': [
        row('Birding Session', 2, [
            'Your checklist shows a session of at least 30 minutes.',
            'Your session is 25 to 29 minutes long.',
            'Your session is 15 to 24 minutes long.',
            'Your session is shorter than 15 minutes.']),
        row('Complete Checklist', 3, [
            'Everything required is in the screenshot.',
            'One required detail is missing or cut off.',
            'Two required details are missing.',
            'Most of the details are missing.'],
            'Required in the screenshot: date, time, duration, location, and every species with a count.'),
    ]},
    'nasa_worldview': {'title': 'Introduction to NASA Worldview Rubric', 'rows': [
        row('Measuring the Hurricane, Questions 1 to 5', 3, [
            'Every answer is complete and correct, with units.',
            'One answer is wrong, incomplete or missing units.',
            'Two answers are wrong, incomplete or missing units.',
            'Three or more answers are wrong or missing.'],
            'Measurements are estimates, so any answer in a reasonable range is correct.'),
        row('Tracking the Hurricane, Questions 6 to 11', 3, [
            'Every answer is complete and correct, with units where they are needed.',
            'One answer is wrong, incomplete or missing units.',
            'Two or three answers are wrong, incomplete or missing units.',
            'Four or more answers are wrong or missing.']),
        row('Other Types of Data, Questions 12 to 15', 2, [
            'Every answer is complete and correct, with units where they are needed.',
            'One answer is wrong, incomplete or missing units.',
            'Two answers are wrong, incomplete or missing units.',
            'Three or more answers are wrong or missing.']),
        row('Challenge Questions, 16 to 18', 2, [
            'You answer all three, and your explanation of what is happening uses what you saw in the imagery.',
            'You answer all three, but the explanation is not clearly connected to what you saw.',
            'One answer is missing, or the explanation is a guess with no reason.',
            'Only one question is answered.']),
    ]},
    'download_qgis': {'title': 'Download QGIS Rubric', 'rows': [
        {'name': 'QGIS Installed', 'points': 2, 'note': '',
         'level_names': ['Complete', 'Partly Complete', 'Missing'], 'level_points': [2, 1, 0],
         'levels': ['The screenshot shows QGIS open with the version number.',
                    'QGIS is open, but the version number is not visible.',
                    'No screenshot is turned in.']},
    ]},
    'podcast_episode': {'title': 'Record Your Own Episode Rubric', 'rows': [
        row('Topic and Placement', 2, [
            'You name the theme your episode belongs to, or propose a new one, and explain what it adds to the series.',
            'You name a theme that fits, but what the episode adds is only mentioned.',
            'The topic fits the course, but the paragraph does not say where it belongs in the series.',
            'The topic has little connection to the course.']),
        row('Sources', 3, [
            'You list at least three credible sources, and all of them are used in the script.',
            'You list at least three credible sources, but one is not used.',
            'You list two credible sources.',
            'You list one credible source.']),
        row('Case Study and Evidence', 3, [
            'The episode follows a specific person, place, event or case, and facts from your research support each claim.',
            'The case is specific, but one claim needs evidence.',
            'The case is general, or several claims need evidence.',
            'There is no case study, or the claims have no evidence.']),
        row('Structure of the Script', 3, [
            'Every required part is there, and each section leads to the next.',
            'Every required part is there, but one section is out of place or hard to follow.',
            'One required part is missing, or the script reads like a list of facts.',
            'Several required parts are missing.'],
            'Required: a hook, a central question or claim, a developed middle and a takeaway.'),
        row('Connection to Maps and Power', 4, [
            'You explain in your own words how your case shows maps or spatial knowledge shaping, or being shaped by, power, culture, cognition or technology.',
            'The connection is correct, but one part is stated without explaining it.',
            'The connection is general and could fit almost any episode.',
            'The connection is only named, or it shows a misunderstanding of the theme.']),
        row('Sound and Length', 2, [
            'The recording is 10 to 12 minutes long, and every word is clear.',
            'The length is right, with one or two distracting sounds or quiet spots.',
            'Parts are hard to hear, or it is up to two minutes too short or too long.',
            'Much of it is hard to hear, or it is more than two minutes too short or too long.']),
        row('Delivery', 3, [
            'You sound like you are talking to a listener, and your pace and tone fit the series.',
            'You sound natural, with one or two sections that sound read aloud.',
            'Most of the episode sounds read aloud, or the pace is hard to follow.',
            'The delivery is flat or rushed for the whole episode.']),
    ]},
    'arcgis_online': {'title': 'Getting Started With ArcGIS Online Rubric', 'rows': [
        row('Getting Started Map', 2, [
            'The map has every layer and setting from the tutorial.',
            'The map is finished, with one small setting that is different.',
            'One layer or step is missing.',
            'The map is started, but most steps are missing.']),
        challenge('First Challenge'), challenge('Second Challenge'),
        row('Sharing and Naming', 2, [
            'All three maps open from your links and have your name on them.',
            'All three maps open, but one does not have your name.',
            'One map does not open, or two do not have your name.',
            'Two or more maps do not open.'],
            'Required: three links, your name on each map, and sharing set to UNC.'),
        row('What You Found', 2, [
            'Both sentences state a specific result and name a place on the map.',
            'Both sentences state a correct result, but one is general.',
            'One sentence is missing or wrong, or both describe the steps instead of a result.',
            'The sentences do not match the maps.'], 'Required: one sentence for each challenge map.'),
    ]},
    'propaganda_map': {'title': 'Propaganda Map Rubric', 'rows': project_rows(
        'a map with one argument about Chapel Hill, and propaganda components chosen to support it.',
        'a paragraph on your argument and the components you used.')},
    'worldview_workshop': {'title': 'NASA Worldview Workshop Rubric', 'rows': project_rows(
        'GIFs for two scenarios, with layers and dates that show the change.',
        'a caption of two to three sentences for each GIF that answers the scenario’s question.')},
    'county_demographics_map': {'title': 'QGIS Map 1 Rubric', 'rows': project_rows(
        'two maps of variables that fit the scenario, each with a title, a legend and labels on the five counties.',
        'a paragraph that explains why your variables measure the need and how you chose the counties.')},
    'campus_navigation_map': {'title': 'QGIS Map 2 Rubric', 'rows': project_rows(
        'layers chosen for the goal, 10 to 12 labeled landmarks, a title, a scale bar and a legend.', '',
        third=row('Labels and Legend', 2, [
            'Every label can be read and does not cover anything important, and the legend uses plain names.',
            'One or two labels are hard to read, or one legend name needs to be changed.',
            'Several labels are hard to read or cover other features, or the legend has layer names such as bus_stops.',
            'Most landmarks have no label, or there is no legend.']))},
    'spatial_analysis_policy': {'title': 'Spatial Analysis Policy Proposal Rubric', 'rows': project_rows(
        'an analysis that answers the policy question, the “Also” step, and a shared map with your names in the title.',
        'one or two slides with your key findings and a specific proposal that follows from them.')},
    'propaganda_map_explanation': {'title': 'Propaganda Map: Your Own Explanation Rubric', 'rows': explanation(
        'What did you add to the map, and why did your group choose one of its components?')},
    'worldview_workshop_explanation': {'title': 'NASA Worldview Workshop: Your Own Explanation Rubric', 'rows': explanation(
        'Why did your group choose one of its layers or date ranges? What could the imagery not show you?')},
    'county_demographics_map_explanation': {'title': 'QGIS Map 1: Your Own Explanation Rubric', 'rows': explanation(
        'Why did your group choose one of its variables? Name one county you left out, and explain why.')},
    'campus_navigation_map_explanation': {'title': 'QGIS Map 2: Your Own Explanation Rubric', 'rows': explanation(
        'What is one layer you left off, and why? What is one design choice you made for someone who has never been to UNC?', solo=True)},
    'spatial_analysis_policy_explanation': {'title': 'Spatial Analysis Policy Proposal: Your Own Explanation Rubric', 'rows': explanation(
        'Which analysis step did you run, and what is one limitation of the data that could change your proposal?')},
    'final_proposal': {'title': 'Final Project Proposal Rubric', 'rows': [
        row('Topic and Option', 2, [
            'You name a specific part of campus life, explain why it matters to your group, and say which option you chose.',
            'All three are there, but why it matters is only mentioned.',
            'The topic is too broad to map, or one of the three is missing.',
            'Only a topic is named.']),
        row('Plan', 3, [
            'Every required part is there and specific enough to start collecting data.',
            'Every required part is there, but one is too general to act on.',
            'One required part is missing.',
            'Several required parts are missing.'],
            'Required: what data you will collect, how you will collect it, and the answers to the questions for your option.'),
    ]},
    'final_product': {'title': 'Final Project Rubric', 'rows': [
        row('Argument', 5, [
            'Your product makes one clear argument about campus, shows what UNC’s own products leave out or get wrong, and every part supports it.',
            'The argument is clear, but one part does not support it, or the institutional view is only mentioned.',
            'The topic is clear, but the argument is not, or the product does not respond to an institutional view.',
            'The product gives information about campus without an argument.']),
        row('Data You Collected', 3, [
            'Your data is central to the product and is strong evidence for your argument.',
            'Your data is used, but one part of the argument needs more of it.',
            'Your data is there but barely used.',
            'Most of the data comes from someone else.'],
            'Required: data collected in person that is not on the UNC GIS site.'),
        row('How You Collected It', 2, [
            'A reader can tell what you collected, where, when and how.',
            'One of those details is missing.',
            'Two of those details are missing.',
            'The method is only mentioned.']),
        row('Analysis or Form', 5, [
            'Story Map: The analysis tool answers a question your argument depends on, and the text explains what the result means. Countercartographic Product: The form shows something a conventional map cannot, and your statement explains why you chose it and how your data became the product.',
            'Story Map: The analysis fits the argument, but the text leaves one link between them unexplained. Countercartographic Product: The form fits the argument, but one part of the statement is general.',
            'Story Map: The analysis is there but does not add to the argument, or the text only says which tool you used. Countercartographic Product: The form does not add to the argument, or the statement only describes the product.',
            'Story Map: The analysis has errors that change the result, or it has no connection to the topic. Countercartographic Product: The product works like a conventional map, or the statement is missing.'],
            'You are graded on the description for the option your group chose.'),
        row('Required Elements', 2, [
            'Every required element is there.',
            'One small element is missing, such as a caption.',
            'One main element is missing, such as the title or an immersive block.',
            'Several main elements are missing.'],
            'Required: everything on the project page’s list for your option.'),
        row('Design', 3, [
            'Your audience can follow the product without help from you.',
            'The product is easy to follow, with one or two things to fix, such as an unclear label.',
            'The audience has to work to follow it.',
            'The product looks unfinished.']),
        row('Creative Choices', 5, [
            'The idea is your group’s own, and you made original choices in both data collection and design.',
            'The idea is your group’s own, with original choices in either data collection or design.',
            'The idea or design follows a common example, with one original choice.',
            'The product closely follows an example from class or the website.']),
    ]},
    'final_presentation': {'title': 'Lightning Presentation Rubric', 'rows': [
        row('Your Argument', 3, [
            'You answer all three questions, and someone who has never seen your product would understand the argument.',
            'You answer all three questions, but one answer is brief or general.',
            'One question is not answered, or most of the time goes to how you made the product.',
            'You describe the product without an argument.'],
            'Required: the problem, why it matters to you, and what your countermap shows that institutional maps do not.',
            'You did not present.'),
        row('Delivery', 2, [
            'You finish on time, sound practiced and speak to the audience.',
            'You finish on time, but parts are read aloud.',
            'You go over time, or most of it is read aloud.',
            'You go far over time or are not prepared to present.'],
            'Required: three minutes or less, with one slide.', 'You did not present.'),
    ]},
    'peer_evaluation': {'title': 'Peer and Self Evaluation Rubric', 'rows': [
        row('Your Part in the Project', 3, [
            'You did a fair share and took part in the group’s decisions.',
            'You did a fair share, but others made most of the decisions.',
            'You did less than a fair share.',
            'You did very little of the work.'],
            'I score this from everyone’s evaluations and what I see on work days.',
            'You did not take part in the project.'),
        row('Your Evaluation', 2, [
            'You give specific examples for everyone, including yourself.',
            'You write about everyone, but one person has no example.',
            'You give mostly ratings with few examples.',
            'You leave out one or more people.'], '', 'No evaluation was turned in.'),
    ]},
}


def names(r): return r.get('level_names', LEVELS)
def points(r): return r.get('level_points') or POINTS[r['points']]
def total(key): return sum(r['points'] for r in RUBRICS[key]['rows'])
