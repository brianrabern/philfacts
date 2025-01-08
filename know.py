from SPARQLWrapper import SPARQLWrapper, JSON
import random
import time
from ai import ai_format

MAX_RETRIES = 5
RETRY_DELAY = 1

entities =[
	'philosophers',
	'philosophical_concepts',
]
# philosophers
had_occupation = 'wdt:P106'
philosopher = 'wd:Q4964182'

# philosophical_concepts
instance_of = 'wdt:P31'
philosophical_concept = 'wd:Q33104279'

# Relations to extract for a philosopher
philosopher_relations = [
	('date_of_birth', 'wdt:P569'),
	('place_of_birth', 'wdt:P19'),
	('student_of', 'wdt:P1066'),
	('notable_work', 'wdt:P800'),
	('studied_at', 'wdt:P69'),
	('worked_at', 'wdt:P108'),
	('supervised', 'wdt:P185')
]

# Relations to extract for a philosophical concept
philosophical_concept_relations = [
('subclass_of', 'wdt:P279'),
('opposite_of', 'wdt:P461'),
]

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
			query = f"""
			SELECT (COUNT(DISTINCT ?entity) AS ?count) WHERE {{
			?entity {had_occupation} {philosopher}.
			}}
			"""
		case 'philosophical_concepts':
			query = f"""
			SELECT (COUNT(DISTINCT ?entity) AS ?count) WHERE {{
			?entity {instance_of} {philosophical_concept}.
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
		# add more cases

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


def get_random_fact(uri, label, type):
	if not uri or not label:
		return None

	description = get_description(uri)
	if not description:
		return None

	# use match and switch
	match type:
		case 'philosophers':
			relations = philosopher_relations
		case 'philosophical_concepts':
			relations = philosophical_concept_relations

	retries = 0
	while retries < MAX_RETRIES:
		relation_name, relation_uri = random.choice(relations)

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


		if data and 'results' in data and 'bindings' in data['results'] and data['results']['bindings']:
			if data['results']['bindings'][0].get('factLabel'):
				object = data['results']['bindings'][0]['factLabel']['value']
			elif data['results']['bindings'][0].get('fact'):
				object = data['results']['bindings'][0]['fact']['value']
			info = {
				"label": label,
				"relation_name": relation_name,
				"object": object,
				"description": description,
				"wikidata_ids": {
					"entity": uri.split('/')[-1],
					"relation": relation_uri
				}
			}
			return info
		else:
			# No fact found, retry after a delay
			retries += 1
			print(f"Retrying ({retries}/{MAX_RETRIES})...")
			time.sleep(RETRY_DELAY)

	# No fact found after all retries
	info = {
			"label": label,
			"description": description
	}
	return info

def find_fact():
	try:
		random_type = random.choice(entities)
		total, random_offset = get_count(random_type)
		print(f"Offset/Total: {random_offset} of {total}")

		uri, label = get_random_entity(random_offset, random_type)
		print("Found entity:", label, uri)

		fact = get_random_fact(uri, label, random_type)
		if fact:
			print(fact)
			formatted = ai_format(fact)
			return formatted
		else:
			print("No fact found.")
			return None
	except Exception as e:
		print(f"An error occurred: {e}")

if __name__ == "__main__":
	import os

	try:
		from config import password, login
	except ImportError:
		login = os.getenv('login')
		password = os.getenv('password')

	from atproto import Client

	count = 0
	while count < 3:
		fact = find_fact()
		if fact:
			break
		count += 1
	if fact:
		print(fact)
	else:
		print("Unable to find a fact after multiple attempts.")

	if fact:
		try:
			client = Client()
			client.login(login, password)
			print("Logged in successfully.")

			post = client.send_post(fact)
			print(f"Posted: {post}")
		except Exception as e:
			print(f"An error occurred: {e}")
