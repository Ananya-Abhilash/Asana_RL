# Realistic static data for Asana simulation
# curated to avoid "non-human" lorem ipsum

PROJECT_TEMPLATES = {
    'Engineering': [
        'Platform Migration', 'API V2 Design', 'Mobile App Refactor', 'Security Audit Q3',
        'Infrastructure Scaling', 'Data Pipeline Optimization', 'Search Index Upgrade',
        'Developer Experience Overhaul', 'Legacy Code Deprecation', 'Cloud Cost Reduction'
    ],
    'Product': [
        'Q3 Roadmap Planning', 'Competitor Analysis', 'User Research Series B',
        'Onboarding Flow Redesign', 'Enterprise Feature Discovery', 'Analytics Dashboard Specs',
        'Pricing Model Revision', 'Customer Feedback Loop', 'Beta Program Management'
    ],
    'Marketing': [
        'Brand Refresh Campaign', 'Q4 Content Calendar', 'Social Media Strategy',
        'Webinar Series: Future of Work', 'Case Study: Big Corp', 'Email Nurture Sequence',
        'SEO Optimization Sprint', 'Conference Prep: TechCrunch', 'Product Launch: Feature X'
    ],
    'Sales': [
        'Enterprise Lead Nurturing', 'Q3 Sales Enablement', 'CRM Cleanup', 
        'Outbound Strategy Review', 'Partner Channel Expansion', 'Sales Training Material',
        'Quarterly Business Reviews', 'Strategic Account Planning'
    ],
    'HR': [
        'Hiring Sprint: Engineering', 'Performance Review Cycle', 'Diversity & Inclusion Initiative',
        'Remote Work Policy Update', 'Benefits Enrollment', 'Office Reopening Plan',
        'Employee Engagement Survey', 'Management Training Workshop'
    ]
}

TASK_VERBS = [
    'Fix', 'Implement', 'Design', 'Research', 'Review', 'Draft', 'Update', 'Optimize',
    'Deploy', 'Test', 'Validate', 'Document', 'Refactor', 'Analyze', 'Coordinate', 'Schedule'
]

TASK_NOUNS_TECH = [
    'API endpoint', 'database schema', 'unit tests', 'integration tests', 'CI/CD pipeline',
    'auth flow', 'logging module', 'caching layer', 'search query', 'frontend component',
    'mobile navigation', 'latency issue', 'memory leak', 'security vulnerability', 'AWS config'
]

TASK_NOUNS_BIZ = [
    'slide deck', 'blog post', 'customer email', 'quarterly report', 'budget spreadsheet',
    'meeting notes', 'competitor matrix', 'user persona', 'press release', 'sales script',
    'onboarding checklist', 'policy document', 'contract template'
]

COMMENTS_GENERIC = [
    "Looks good to me.",
    "Can you clarify the second point?",
    "Let's discuss this in the standup.",
    "Blocking on dependency X.",
    "Done. Merged to production.",
    "Please review attached docs.",
    "Updating the deadline to next week.",
    "Great work on this!",
    "Marking as high priority.",
    "Moving to blocked status."
]

JOB_TITLES = [
    "Software Engineer", "Senior Software Engineer", "Staff Engineer", "Engineering Manager",
    "Product Manager", "Product Designer", "Marketing Manager", "Sales Representative",
    "Customer Success Manager", "Data Scientist", "DevOps Engineer", "HR Specialist",
    "QA Engineer", "Technical Writer", "Chief of Staff"
]
