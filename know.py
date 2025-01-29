from SPARQLWrapper import SPARQLWrapper, JSON
import random
import time
import json
from ai import ai_format
import re

MAX_RETRIES = 5
RETRY_DELAY = 1

entities =[
	'philosophers',
	'philosophical_concepts',
	'philosophical_movements',
	'philosophical_texts',
    # 'intellectual_debates',
	# 'philosophical_branches',
    # 'philosophical_institutions'
]

had_occupation = 'wdt:P106'
instance_of = 'wdt:P31'

# philosophers
philosopher = 'wd:Q4964182'
philosopher_relations = [
	('date_of_birth', 'wdt:P569'),
	('place_of_birth', 'wdt:P19'),
	('student_of', 'wdt:P1066'),
	('notable_work', 'wdt:P800'),
	('studied_at', 'wdt:P69'),
	('worked_at', 'wdt:P108'),
	('doctoral_advisor', 'wdt:P184'),
	('supervised', 'wdt:P185'),
	('influenced_by', 'wdt:P737'),
	('date_of_death', 'wdt:P570'),
	('place_of_death', 'wdt:P20'),
	('manner_of_death', 'wdt:P1196'),
	('award_received', 'wdt:P166'),
	('movement', 'wdt:P135'),
	('significant_event', 'wdt:P793'),
	('student_was', 'wdt:P185'),
	('intellectual_rival', 'wdt:P463'),
    ('debated', 'wdt:P793'),
    ('correspondence_with', 'wdt:P2875'),
    ('critical_reception', 'wdt:P4444'),
    ('notable_idea', 'wdt:P7937'),
    ('paradigm', 'wdt:P6104')
]

# Philosophical Texts
philosophical_text = 'wd:Q7725634'
text_relations = [
    ('main_subject', 'wdt:P921'),
    ('author', 'wdt:P50'),
    ('influenced', 'wdt:P737'),
    ('cited_by', 'wdt:P2860'),
    ('conflicting_view', 'wdt:P461')  # Opposite philosophical positions
]


# philosophical_concepts
philosophical_concept = 'wd:Q33104279'
#philosophical_movements
philosophical_movement = 'wd:Q2915955'

# #philosophical_branches
# philosophical_branch = 'wd:Q22811234'


def query_wikidata(query):
	try:
		endpoint = "https://query.wikidata.org/sparql"
		sparql = SPARQLWrapper(endpoint)
		sparql.setQuery(query)
		sparql.setReturnFormat(JSON)
		results = sparql.query().convert()
		return results
	except Exception as e:
		print(f"Error querying Wikidata: {e}")
		return None


def get_count(type):
	# use match and switch
	match type:
		case 'philosophers':
			condition = f"?entity {had_occupation} {philosopher}."
		case 'philosophical_concepts':
			condition = f"?entity {instance_of} {philosophical_concept}."
		# case 'philosophical_branches':
		# 	condition = f"?entity {instance_of} {philosophical_branch}."
		case 'philosophical_movements':
			condition = f"?entity {instance_of} {philosophical_movement}."
		case 'philosophical_texts':
			condition = f"?entity {instance_of} {philosophical_text}."

	query = f"""
			SELECT (COUNT(DISTINCT ?entity) AS ?count) WHERE {{
			{condition}
			}}
			"""

	results = query_wikidata(query)
	count = int(results['results']['bindings'][0]['count']['value'])
	offset = random.randint(0, count - 1)
	return count, offset


def get_random_entity(random_offset, type):
	match type:
		case 'philosophers':
			statement = f'?entity {had_occupation} {philosopher}.'
		case 'philosophical_concepts':
			statement = f'?entity {instance_of} {philosophical_concept}.'
		case 'philosophical_movements':
			statement = f'?entity {instance_of} {philosophical_movement}.'
		case 'philosophical_texts':
			statement = f'?entity {instance_of} {philosophical_text}.'

	query = f"""
			SELECT DISTINCT ?entity ?entityLabel WHERE {{
				SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en" . }}
				{{
					SELECT DISTINCT ?entity WHERE {{
					{statement}
					}}
					LIMIT 1 OFFSET {random_offset}
				}}
			}}
			"""

	print(f"Querying Wikidata for random {type}...")
	results = query_wikidata(query)

	if 'results' in results and 'bindings' in results['results'] and results['results']['bindings']:
		uri = results['results']['bindings'][0]['entity']['value']
		if results['results']['bindings'][0]['entityLabel']['value']:
			label = results['results']['bindings'][0]['entityLabel']['value']
		else:
			label = None
			# try again with a different offset
			uri, label = get_random_entity(random.randint(10, 100), type)
		return uri, label
	else:
		return None, None  # In case no result is returned


def get_description(entity_uri):
	query = f"""
	SELECT ?description WHERE {{
		<{entity_uri}> schema:description ?description.
		FILTER(LANG(?description) = "en")
	}}
	"""

	data = query_wikidata(query)
	if data and 'results' in data and 'bindings' in data['results'] and data['results']['bindings']:
		description = data['results']['bindings'][0]['description']['value']
		return description
	else:
		return None

def get_image(entity_uri):
	print("getting image for", entity_uri)
	query = f"""
	SELECT ?image WHERE {{
		<{entity_uri}> wdt:P18 ?image.
	}}
	"""

	data = query_wikidata(query)
	print("image data", data)
	if data and 'results' in data and 'bindings' in data['results'] and data['results']['bindings']:
		image_url = data['results']['bindings'][0]['image']['value']
		return image_url
	else:
		return None


# Write a single QID to JSON file for record-keeping
def write_qid(qid):
	try:
		with open('past_posts.json', 'r') as f:
			old_qids = json.load(f)
	except FileNotFoundError:
		old_qids = {}

	old_qids[qid] = True

	with open('past_posts.json', 'w') as f:
		json.dump(old_qids, f)

	return True

# Read QIDs from JSON file
def read_qids():
	try:
		with open('past_posts.json', 'r') as f:
			qids = json.load(f)
	except FileNotFoundError:
		qids = {}
	return qids


def get_random_fact(uri, label, type):
	if not uri or not label:
		return None, None

	description = get_description(uri)
	if not description:
		return None, None

	image = get_image(uri)

	# use match and switch
	if type == 'philosophers' or type == 'philosophical_texts':
		retries = 0
		while retries < MAX_RETRIES:
			if type == 'philosophers':
				relation_name, relation_uri = random.choice(philosopher_relations)
			elif type == 'philosophical_texts':
				relation_name, relation_uri = random.choice(text_relations)

			query = f"""
				SELECT ?fact ?factLabel WHERE {{
					<{uri}> {relation_uri} ?fact.
					OPTIONAL {{
						?fact rdfs:label ?factLabel.
						FILTER(LANG(?factLabel) = "en")
					}}
				}}
				"""

			print(f"Getting random fact for {label} relation {relation_name}...")
			data = query_wikidata(query)
			print("data", data)


			if data and 'results' in data and 'bindings' in data['results'] and data['results']['bindings']:
				if data['results']['bindings'][0].get('factLabel'):
					object = data['results']['bindings'][0]['factLabel']['value']
				elif data['results']['bindings'][0].get('fact'):
					object = data['results']['bindings'][0]['fact']['value']

				fact = {
					"label": label,
					"relation_name": relation_name,
					"object": object,
					"description": description,
					"wikidata_ids": {
						"entity": uri.split('/')[-1],
						"relation": relation_uri
					}
				}

				qids = read_qids()
				print("qids", qids)
				if f"{uri.split('/')[-1]}{relation_uri}" in qids:
					print("Fact already posted, retrying...")
					retries += 1
					time.sleep(RETRY_DELAY)
					continue
				else:
					write_qid(f"{uri.split('/')[-1]}{relation_uri}")
					return fact, image
			else:
				# No fact found, retry after a delay
				retries += 1
				print(f"Retrying ({retries}/{MAX_RETRIES})...")
				time.sleep(RETRY_DELAY)

		fact = {
				"label": label,
				"description": description,
				"wikidata_ids": {
					"entity": uri.split('/')[-1]
				}
		}
		qids = read_qids()
		if f"{uri.split('/')[-1]}" in qids:
			print("Fact already posted, retrying...")
			retries += 1
			time.sleep(RETRY_DELAY)
		else:
			write_qid(f"{uri.split('/')[-1]}")
			return fact, image
	else:
		fact = {
			"label": label,
			"description": description,
			"wikidata_ids": {
				"entity": uri.split('/')[-1]
			}
		}
		qids = read_qids()
		if f"{uri.split('/')[-1]}" in qids:
			print("Fact already posted, retrying...")
			retries += 1
			time.sleep(RETRY_DELAY)
		else:
			write_qid(f"{uri.split('/')[-1]}")
			return fact, image


def find_fact():
	try:
		print("Finding a fact...")

		random_type = random.choice(entities)
		total, random_offset = get_count(random_type)
		print(f"Offset/Total: {random_offset} of {total}")

		uri, label = get_random_entity(random_offset, random_type)
		print("Found entity:", label, uri)

		fact,image = get_random_fact(uri, label, random_type)
		if fact:
			print("Found fact:", fact)
			formatted = ai_format(fact)
			print("Formatted fact:", formatted, image)
			return formatted, image
		else:
			print("No fact found.")
			return None, None
	except Exception as e:
		print(f"An error occurred: {e}")
		return None, None


def find_hashtags(text):
    tags = []
    # Iterate over hashtag matches
    for match in re.finditer(r'#(\w+)', text):
        # Get character-based start/end
        char_start = match.start()
        char_end = match.end()
        # Convert to byte positions
        byte_start = len(text[:char_start].encode('utf-8'))
        byte_end = len(text[:char_end].encode('utf-8'))
        tags.append({
            "index": {"byteStart": byte_start, "byteEnd": byte_end},
            "features": [{
                "$type": "app.bsky.richtext.facet#tag",
                "tag": match.group(1)
            }]
        })
    return tags

def find_wikidata_link(text):
    links = []
    # Match QIDs inside parentheses
    for match in re.finditer(r'\(\s*(Q\d+)\s*\)', text):
        qid = match.group(1)
        # Character positions for the QID (group 1)
        char_start = match.start(1)
        char_end = match.end(1)
        # Convert to byte positions
        byte_start = len(text[:char_start].encode('utf-8'))
        byte_end = len(text[:char_end].encode('utf-8'))
        links.append({
            "index": {"byteStart": byte_start, "byteEnd": byte_end},
            "features": [{
                "$type": "app.bsky.richtext.facet#link",
                "uri": f"https://www.wikidata.org/wiki/{qid}"
            }]
        })
    return links


if __name__ == "__main__":
	import os
	import requests
	from atproto import Client

	try:
		from config import password, login
	except ImportError:
		login = os.getenv('login')
		password = os.getenv('password')


	# Try to find a fact
	count = 0
	while count < 3:
		fact,image = find_fact()
		if fact:
			break
		count += 1

	# Post the fact to Bluesky
	if fact:
		print("fact", fact)
		print("image", image)
		try:
			client = Client()
			client.login(login, password)
			print("Logged in successfully.")

			# Find hashtags in the formatted fact
			tags = find_hashtags(fact)
			links = find_wikidata_link(fact)
			facets = tags + links
			print("facets", facets)

			   # Fetch the image from the URL
			img_data = None
			if image:
				response = requests.get(image, allow_redirects=True)
				if response.status_code == 200:
					image_url = response.url
					print("image url", image_url)
					ret = requests.get(image_url)
					img_data = ret.content
					print("Fetched image data", img_data)

			if img_data:
				# Post the fact with the image
				post_data = {
					"text": fact,
					"facets": facets,
					"image": img_data,
					"image_alt": fact
				}
				print("post_data", post_data)
				client.send_image(
					**post_data
				)
				print("Posted fact and image.")
			else:
				# Post the fact without an image
				# client.send_post(fact)
				post_data = {
					"text": fact,
					"facets": facets
				}
				print("post_data", post_data)
				client.send_post(
					**post_data
				)
				print("Posted fact without image.")
		except Exception as e:
			print(f"An error occurred: {e}")


	# test = '"Did you know that Xuanxue is post-classical Chinese philosophy bringing together Daoist and Confucian beliefs? (Q599057)" #ChinesePhilosophy #Daoism #Confucianism'
	# entities = find_hashtags(test)
	# print("entities", entities)
