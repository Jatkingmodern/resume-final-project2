"""
Safe SQL execution engine with injection prevention and fuzzy search capabilities.
Handles read-only database queries with security validation.
"""

import re
from typing import Dict, Any, List

class SQLExecutor:
    """
    Secure SQL executor for business analytics queries.

    Features:
    - SQL injection prevention
    - Read-only query validation
    - Fuzzy text matching with pg_trgm
    - Performance optimization
    - Query result formatting
    """

    # Dangerous SQL keywords that are blocked
    DANGEROUS_KEYWORDS = [
        'DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 'CREATE', 'TRUNCATE',
        'GRANT', 'REVOKE', 'EXEC', 'EXECUTE', 'CALL', 'MERGE', 'REPLACE'
    ]

    def __init__(self, database_url: str):
        self.database_url = database_url
        # Initialize your database client here
        # self.db_client = create_client(database_url)

    def execute_sql(self, query: str) -> Dict[str, Any]:
        """
        Execute a SQL query with safety checks and result formatting.

        Args:
            query: SQL query string (SELECT only)

        Returns:
            Dictionary with query results or error information
        """
        try:
            print(f"🔍 Executing SQL: {query[:100]}{'...' if len(query) > 100 else ''}")

            # Security validation
            if not self._is_safe_query(query):
                return {
                    "error": "Query rejected: Only SELECT queries are allowed",
                    "query": query
                }

            # Set up similarity threshold for fuzzy matching
            self._setup_similarity_threshold()

            # Execute the query
            # result = self.db_client.execute(query)

            # Mock result for example
            result = {
                "data": [
                    {"product_name": "Coffee", "total_sales": 1250.50, "quantity": 45},
                    {"product_name": "Tea", "total_sales": 890.25, "quantity": 32}
                ]
            }

            if result.get("data"):
                print(f"✅ Query successful: {len(result['data'])} rows returned")
                return {
                    "success": True,
                    "data": result["data"],
                    "row_count": len(result["data"]),
                    "query": query
                }
            else:
                print("ℹ️ Query returned no data")
                return {
                    "success": True,
                    "data": [],
                    "row_count": 0,
                    "query": query,
                    "message": "Query executed successfully but returned no results"
                }

        except Exception as e:
            error_msg = str(e)
            print(f"❌ Query failed: {error_msg}")

            # Provide helpful error messages
            if "similarity" in error_msg.lower():
                return {
                    "error": f"Similarity search not available: {error_msg}. Try using exact matching with LIKE or = instead.",
                    "query": query
                }
            else:
                return {
                    "error": f"Query execution failed: {error_msg}",
                    "query": query
                }

    def _is_safe_query(self, query: str) -> bool:
        """
        Validate that the query is safe (read-only operations only).

        Args:
            query: SQL query string

        Returns:
            True if query is safe, False otherwise
        """
        query_upper = query.upper().strip()

        # Allow WITH clauses (CTEs) followed by SELECT, or direct SELECT
        if not (query_upper.startswith('WITH') or query_upper.startswith('SELECT')):
            return False

        # Check for dangerous keywords
        for keyword in self.DANGEROUS_KEYWORDS:
            if re.search(r'\b' + keyword + r'\b', query_upper):
                return False

        return True

    def _setup_similarity_threshold(self):
        """Set up PostgreSQL similarity threshold for fuzzy matching."""
        try:
            setup_query = "SELECT set_limit(0.25);"
            # self.db_client.execute(setup_query)
            print("✅ Similarity threshold set to 0.25")
        except Exception as e:
            print(f"⚠️ Warning: Could not set similarity threshold: {e}")

    def get_schema_info(self) -> str:
        """
        Get database schema information for the AI assistant.

        Returns:
            Formatted schema description
        """
        return """
Database Schema:

Table: sales_transactions
Columns:
- id (bigint): Primary key
- receipt_id (text): Unique receipt identifier
- sale_timestamp (timestamptz): When the sale occurred
- register_id (text): Cash register identifier
- location_name (text): Store location name
- product_name (text): Name of the product sold
- quantity (float): Quantity sold
- unit_price (float): Price per unit in currency
- created_at (timestamptz): Record creation time
- updated_at (timestamptz): Record update time

Table: customers
Columns:
- customer_id (bigint): Primary key
- email (text): Customer email
- first_name (text): Customer first name
- last_name (text): Customer last name
- phone (text): Customer phone number
- registration_date (timestamptz): When customer registered
- total_spent (float): Lifetime customer value

Note: This database contains e-commerce transaction data.
To calculate total sales amount, use: unit_price * quantity
Use similarity search for product names when exact matches might not work.
The pg_trgm extension is available for fuzzy text matching with similarity() function.
"""

    def suggest_query_improvements(self, query: str) -> List[str]:
        """
        Analyze a query and suggest performance improvements.

        Args:
            query: SQL query string

        Returns:
            List of improvement suggestions
        """
        suggestions = []
        query_lower = query.lower()

        # Check for common performance issues
        if 'select *' in query_lower:
            suggestions.append("Consider selecting only needed columns instead of SELECT *")

        if 'like' in query_lower and 'similarity(' not in query_lower:
            suggestions.append("Consider using similarity() function for fuzzy text matching")

        if 'order by' not in query_lower and 'limit' in query_lower:
            suggestions.append("Add ORDER BY clause when using LIMIT for consistent results")

        if query_lower.count('select') > 1 and 'union' not in query_lower:
            suggestions.append("Consider using CTEs (WITH clauses) for complex subqueries")

        return suggestions
