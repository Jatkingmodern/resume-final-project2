# 📊 Query Examples and Business Insights

This document showcases real-world examples of how the AI agent handles business queries and generates insights.

## 🔍 Sales Analytics Examples

### Basic Sales Queries

**Query**: "What were our total sales yesterday?"

**Generated SQL**:
```sql
SELECT 
    SUM(unit_price * quantity) as total_sales,
    COUNT(DISTINCT receipt_id) as total_orders,
    AVG(unit_price * quantity) as avg_order_value
FROM sales_transactions 
WHERE sale_timestamp::date = (NOW() AT TIME ZONE 'UTC')::date - INTERVAL '1 day';
```

**AI Response**: 
"Yesterday's performance shows total sales of $12,450.75 across 156 orders, with an average order value of $79.81. This represents a 12% increase compared to the previous day."

---

### Product Performance Analysis

**Query**: "Show me the top 10 best-selling products this month"

**Generated SQL**:
```sql
SELECT 
    product_name,
    SUM(quantity) as total_quantity,
    SUM(unit_price * quantity) as total_revenue,
    COUNT(DISTINCT receipt_id) as order_count,
    AVG(unit_price) as avg_price
FROM sales_transactions 
WHERE sale_timestamp >= DATE_TRUNC('month', NOW() AT TIME ZONE 'UTC')
GROUP BY product_name 
ORDER BY total_revenue DESC 
LIMIT 10;
```

**AI Response**:
"Here are your top 10 products by revenue this month:

1. **Wireless Bluetooth Headphones** - $8,450 (45 units sold)
2. **Smartphone Case Premium** - $6,200 (124 units sold)
3. **USB-C Charging Cable** - $4,100 (205 units sold)
...

Your wireless headphones are your clear revenue leader with the highest average selling price at $187.78."

---

## 👥 Customer Analytics Examples

### Customer Segmentation

**Query**: "Who are our top 5 customers by lifetime value?"

**Generated SQL**:
```sql
SELECT 
    c.customer_id,
    c.email,
    c.first_name,
    c.last_name,
    SUM(st.unit_price * st.quantity) as lifetime_value,
    COUNT(DISTINCT st.receipt_id) as total_orders,
    AVG(st.unit_price * st.quantity) as avg_order_value,
    MAX(st.sale_timestamp) as last_purchase
FROM customers c
JOIN sales_transactions st ON c.customer_id = st.customer_id
GROUP BY c.customer_id, c.email, c.first_name, c.last_name
ORDER BY lifetime_value DESC
LIMIT 5;
```

**AI Response**:
"Your top 5 VIP customers are:

1. **Sarah Johnson** (sarah.j@email.com) - $2,847 lifetime value (23 orders)
2. **Mike Chen** (mike.chen@email.com) - $2,390 lifetime value (15 orders)
3. **Lisa Rodriguez** (lisa.r@email.com) - $2,156 lifetime value (31 orders)

These customers represent 18% of your total revenue. Consider implementing a VIP loyalty program to retain them."

---

### At-Risk Customer Identification

**Query**: "Find customers who haven't purchased in 30 days but were active before"

**Generated SQL**:
```sql
SELECT 
    c.customer_id,
    c.email,
    c.first_name,
    MAX(st.sale_timestamp) as last_purchase,
    SUM(st.unit_price * st.quantity) as lifetime_value,
    COUNT(DISTINCT st.receipt_id) as total_orders
FROM customers c
JOIN sales_transactions st ON c.customer_id = st.customer_id
GROUP BY c.customer_id, c.email, c.first_name
HAVING MAX(st.sale_timestamp) < NOW() - INTERVAL '30 days'
    AND MAX(st.sale_timestamp) > NOW() - INTERVAL '90 days'
ORDER BY lifetime_value DESC;
```

**AI Response**:
"I found 47 at-risk customers who were active in the last 90 days but haven't purchased in 30+ days. The top 10 by lifetime value represent $8,450 in potential lost revenue. 

**Recommended Actions**:
- Send personalized re-engagement emails
- Offer 10-15% discount to win them back
- Highlight new products similar to their past purchases"

---

## 🔍 Advanced Fuzzy Search Examples

### Product Search with Typos

**Query**: "Show sales for cappucino products" (misspelled)

**Generated SQL**:
```sql
SELECT 
    product_name,
    similarity(product_name, 'cappucino') as match_score,
    SUM(quantity) as total_sold,
    SUM(unit_price * quantity) as total_revenue
FROM sales_transactions 
WHERE similarity(product_name, 'cappucino') > 0.25
GROUP BY product_name
ORDER BY similarity(product_name, 'cappucino') DESC;
```

**AI Response**:
"I found products matching 'cappucino' (I assume you meant cappuccino):

1. **Cappuccino Large** - 89% match - 245 units sold, $1,225 revenue
2. **Iced Cappuccino** - 76% match - 156 units sold, $780 revenue
3. **Cappuccino Decaf** - 72% match - 67 units sold, $335 revenue

Total cappuccino sales: 468 units, $2,340 revenue"

---

## 📈 Business Intelligence Insights

### Trend Analysis

**Query**: "Compare this month's sales to last month by category"

**Generated SQL**:
```sql
WITH monthly_sales AS (
    SELECT 
        DATE_TRUNC('month', sale_timestamp) as month,
        CASE 
            WHEN product_name ILIKE '%coffee%' OR product_name ILIKE '%cappuccino%' THEN 'Beverages'
            WHEN product_name ILIKE '%phone%' OR product_name ILIKE '%headphone%' THEN 'Electronics'
            WHEN product_name ILIKE '%book%' THEN 'Books'
            ELSE 'Other'
        END as category,
        SUM(unit_price * quantity) as revenue
    FROM sales_transactions 
    WHERE sale_timestamp >= NOW() - INTERVAL '2 months'
    GROUP BY month, category
)
SELECT 
    category,
    SUM(CASE WHEN month = DATE_TRUNC('month', NOW()) THEN revenue ELSE 0 END) as this_month,
    SUM(CASE WHEN month = DATE_TRUNC('month', NOW()) - INTERVAL '1 month' THEN revenue ELSE 0 END) as last_month,
    ROUND(
        (SUM(CASE WHEN month = DATE_TRUNC('month', NOW()) THEN revenue ELSE 0 END) - 
         SUM(CASE WHEN month = DATE_TRUNC('month', NOW()) - INTERVAL '1 month' THEN revenue ELSE 0 END)) /
        NULLIF(SUM(CASE WHEN month = DATE_TRUNC('month', NOW()) - INTERVAL '1 month' THEN revenue ELSE 0 END), 0) * 100, 2
    ) as growth_percentage
FROM monthly_sales
GROUP BY category
ORDER BY this_month DESC;
```

**AI Response**:
"Month-over-month category performance:

📱 **Electronics**: $15,600 (+23.5% growth) - Strong performance!
☕ **Beverages**: $8,200 (+8.1% growth) - Steady growth
📚 **Books**: $2,100 (-12.3% decline) - Needs attention
🔧 **Other**: $4,800 (+2.1% growth) - Stable

**Key Insights**:
- Electronics driving overall growth with new smartphone launches
- Beverages showing consistent demand 
- Books category declining - consider promotional campaigns
- Overall business trending upward with 18.2% total growth"

---

## 🎯 Actionable Recommendations

### Inventory Optimization

**Query**: "Which products should I restock based on sales velocity?"

**AI Analysis Process**:
1. Calculate sales velocity (units sold per day)
2. Identify trending products
3. Consider seasonality
4. Factor in profit margins

**Sample Response**:
"Based on sales velocity analysis:

**🚨 Urgent Restocking (High velocity, low current stock)**:
- Wireless Earbuds Pro - 15 units/day velocity
- Premium Phone Cases - 12 units/day velocity

**📈 Growth Opportunities**:
- Gaming Accessories - 300% growth this month
- Eco-friendly Products - Emerging trend

**💰 High-Margin Focus**:
- Premium Headphones - 45% margin, steady demand
- Specialty Cables - 60% margin, consistent sales"

---

## 💡 Tips for Effective Queries

### Best Practices

1. **Be Specific with Time Ranges**
   - ✅ "Last 30 days" vs ❌ "Recently"
   - ✅ "This quarter" vs ❌ "Lately"

2. **Use Business Terms**
   - ✅ "Revenue" vs ❌ "Money stuff"
   - ✅ "Customer lifetime value" vs ❌ "How much customers spend"

3. **Ask Follow-up Questions**
   - "What factors might explain this trend?"
   - "How does this compare to industry benchmarks?"
   - "What actions should I take based on this data?"

4. **Combine Multiple Metrics**
   - Revenue + quantity + customer count
   - Growth rates + absolute numbers
   - Current performance + historical context

---

*This AI agent learns from each interaction and continuously improves its business intelligence capabilities.*
