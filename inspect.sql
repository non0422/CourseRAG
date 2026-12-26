\d embedding_metadata
SELECT source, count(*) AS chunks FROM embedding_metadata GROUP BY source;
SELECT source, chunk_index, heading, vector_dims(embedding) AS dims,
       left(embedding::text, 42) AS preview
FROM embedding_metadata ORDER BY source, chunk_index LIMIT 5;
