// Contoh LOAD CSV untuk modul Word (PRD-2)
LOAD CSV WITH HEADERS FROM 'file:///twitter_retweet_nodes.csv' AS row
MERGE (p:Person {id: toInteger(row.id)})
SET p.name = row.name, p.followers = toInteger(row.followers),
    p.role = row.role, p.community = row.community;

LOAD CSV WITH HEADERS FROM 'file:///twitter_retweet_edges.csv' AS row
MATCH (a {id: toInteger(row.source)}), (b {id: toInteger(row.target)})
MERGE (a)-[r:REL {type: row.type}]->(b)
SET r.weight = toInteger(row.weight), r.timestamp = row.timestamp;
