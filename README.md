# S3 Cache
A package that provides a way to cache data to S3. The problem it tries to solve is how to reduce write operations to DynamoDB. Consider the following:
1. A Lambda function is invoked that creates data to write to DynamoDB.
2. Some of those key-value pairs are the same. E.g., ("a", 1) when ("a", 1) already exists in the database.
3. Write capacities are consumed in writing key-value pairs that are identical.

Lambda functions are ephemeral; we can't rely on the file system to cache results. A work-around is to cache the data to S3 and pull that cache the next time the function is invoked.

## License
This project is distributed under the MIT license. Please see `LICENSE` for more information. 
