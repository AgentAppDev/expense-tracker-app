import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  ActivityIndicator,
  TouchableOpacity,
  RefreshControl,
} from 'react-native';
import { useRouter } from 'expo-router';
import { apiClient } from '../../lib/api';
import { useTheme } from '../../theme/ThemeProvider';

interface CategorySummary {
  category: string;
  total: number;
  count: number;
}

interface MonthSummary {
  month: string;
  year: number;
  total_expenses: number;
  total_amount: number;
  category_breakdown: CategorySummary[];
  top_category: string | null;
}

export default function DashboardScreen() {
  const { theme } = useTheme();
  const router = useRouter();
  const [summary, setSummary] = useState<MonthSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const fetchSummary = async () => {
    try {
      const response = await apiClient.get('/expenses/summary/month');
      setSummary(response.data);
    } catch (error) {
      console.error('Failed to fetch summary:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    fetchSummary();
  }, []);

  const onRefresh = () => {
    setRefreshing(true);
    fetchSummary();
  };

  const getCategoryColor = (category: string): string => {
    const colors: { [key: string]: string } = {
      Food: '#FF6B6B',
      Transport: '#4ECDC4',
      Shopping: '#95E1D3',
      Entertainment: '#FFE66D',
      Other: '#A8DADC',
    };
    return colors[category] || '#999';
  };

  if (loading) {
    return (
      <View style={[styles.container, { backgroundColor: theme.colors.background }]}>
        <ActivityIndicator size="large" color={theme.colors.primary} />
      </View>
    );
  }

  return (
    <ScrollView
      style={[styles.container, { backgroundColor: theme.colors.background }]}
      refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
    >
      <View style={styles.content}>
        {/* Header */}
        <View style={styles.header}>
          <Text style={[styles.title, { color: theme.colors.text }]}>
            {summary?.month} {summary?.year}
          </Text>
          <Text style={[styles.subtitle, { color: theme.colors.textSecondary }]}>
            Spending Dashboard
          </Text>
        </View>

        {/* Summary Cards */}
        <View style={styles.summaryCards}>
          <View style={[styles.card, { backgroundColor: theme.colors.surface }]}>
            <Text style={[styles.cardLabel, { color: theme.colors.textSecondary }]}>
              Total Spent
            </Text>
            <Text style={[styles.cardValue, { color: theme.colors.primary }]}>
              ${summary?.total_amount.toFixed(2) || '0.00'}
            </Text>
          </View>

          <View style={[styles.card, { backgroundColor: theme.colors.surface }]}>
            <Text style={[styles.cardLabel, { color: theme.colors.textSecondary }]}>
              Expenses
            </Text>
            <Text style={[styles.cardValue, { color: theme.colors.text }]}>
              {summary?.total_expenses || 0}
            </Text>
          </View>
        </View>

        {summary?.top_category && (
          <View style={[styles.card, styles.topCategoryCard, { backgroundColor: theme.colors.surface }]}>
            <Text style={[styles.cardLabel, { color: theme.colors.textSecondary }]}>
              Top Category
            </Text>
            <Text style={[styles.cardValue, { color: theme.colors.text }]}>
              {summary.top_category}
            </Text>
          </View>
        )}

        {/* Category Breakdown */}
        <View style={styles.section}>
          <Text style={[styles.sectionTitle, { color: theme.colors.text }]}>
            Category Breakdown
          </Text>
          {summary?.category_breakdown.map((cat) => (
            <View
              key={cat.category}
              style={[styles.categoryRow, { backgroundColor: theme.colors.surface }]}
            >
              <View style={styles.categoryInfo}>
                <View
                  style={[
                    styles.categoryDot,
                    { backgroundColor: getCategoryColor(cat.category) },
                  ]}
                />
                <View style={styles.categoryTextContainer}>
                  <Text style={[styles.categoryName, { color: theme.colors.text }]}>
                    {cat.category}
                  </Text>
                  <Text style={[styles.categoryCount, { color: theme.colors.textSecondary }]}>
                    {cat.count} {cat.count === 1 ? 'expense' : 'expenses'}
                  </Text>
                </View>
              </View>
              <Text style={[styles.categoryAmount, { color: theme.colors.text }]}>
                ${cat.total.toFixed(2)}
              </Text>
            </View>
          ))}
        </View>

        {/* Action Button */}
        <TouchableOpacity
          style={[styles.button, { backgroundColor: theme.colors.primary }]}
          onPress={() => router.push('/app/expenses')}
        >
          <Text style={styles.buttonText}>View All Expenses</Text>
        </TouchableOpacity>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  content: {
    padding: 16,
  },
  header: {
    marginBottom: 24,
  },
  title: {
    fontSize: 28,
    fontWeight: 'bold',
    marginBottom: 4,
  },
  subtitle: {
    fontSize: 16,
  },
  summaryCards: {
    flexDirection: 'row',
    gap: 12,
    marginBottom: 12,
  },
  card: {
    flex: 1,
    padding: 16,
    borderRadius: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  topCategoryCard: {
    marginBottom: 24,
  },
  cardLabel: {
    fontSize: 14,
    marginBottom: 8,
  },
  cardValue: {
    fontSize: 24,
    fontWeight: 'bold',
  },
  section: {
    marginBottom: 24,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    marginBottom: 16,
  },
  categoryRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    borderRadius: 12,
    marginBottom: 8,
  },
  categoryInfo: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  categoryDot: {
    width: 12,
    height: 12,
    borderRadius: 6,
    marginRight: 12,
  },
  categoryTextContainer: {
    flex: 1,
  },
  categoryName: {
    fontSize: 16,
    fontWeight: '600',
    marginBottom: 2,
  },
  categoryCount: {
    fontSize: 12,
  },
  categoryAmount: {
    fontSize: 16,
    fontWeight: 'bold',
  },
  button: {
    padding: 16,
    borderRadius: 12,
    alignItems: 'center',
    marginTop: 8,
  },
  buttonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: 'bold',
  },
});
