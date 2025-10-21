#!/usr/bin/env python3
"""Test advanced clustering system components"""

def test_clustering_imports():
    """Test clustering algorithm imports"""
    try:
        from sklearn.cluster import DBSCAN, KMeans
        print("✅ Scikit-learn clustering imported")
        
        from advanced_clustering_solver import AdvancedClusteringSolver
        print("✅ Advanced clustering solver imported")
        
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_data_loading():
    """Test data loading for clustering"""
    try:
        from optimized_data_loader import load_travel_matrix_data
        data = load_travel_matrix_data()
        
        print(f"✅ Data loaded: {len(data['stops'])} stops, {data['total_students']} students")
        print(f"✅ Depot index: {data['depot']} ({data['stops'][data['depot']]})")
        
        return True
    except Exception as e:
        print(f"❌ Data loading error: {e}")
        return False

def test_clustering_stages():
    """Test individual clustering stages"""
    try:
        from optimized_data_loader import load_travel_matrix_data
        from advanced_clustering_solver import AdvancedClusteringSolver
        
        data = load_travel_matrix_data()
        solver = AdvancedClusteringSolver(data)
        
        # Test Stage 1: K-Medoids
        print("Testing K-Medoids clustering...")
        clusters = solver._kmedoids_clustering()
        print(f"✅ K-Medoids: {len(clusters)} clusters created")
        
        # Test Stage 2: DBSCAN
        print("Testing DBSCAN refinement...")
        refined = solver._dbscan_refinement(clusters)
        print(f"✅ DBSCAN: {len(refined)} refined clusters")
        
        return True
    except Exception as e:
        print(f"❌ Clustering stages error: {e}")
        return False

def main():
    print("🧪 Testing Advanced Clustering System")
    print("=" * 50)
    
    # Test imports
    print("\n1. Testing clustering imports...")
    imports_ok = test_clustering_imports()
    
    # Test data loading
    print("\n2. Testing data loading...")
    data_ok = test_data_loading()
    
    # Test clustering stages
    print("\n3. Testing clustering stages...")
    stages_ok = test_clustering_stages()
    
    # Summary
    print(f"\n📊 TEST SUMMARY")
    print(f"Imports: {'✅ PASS' if imports_ok else '❌ FAIL'}")
    print(f"Data Loading: {'✅ PASS' if data_ok else '❌ FAIL'}")
    print(f"Clustering Stages: {'✅ PASS' if stages_ok else '❌ FAIL'}")
    
    if imports_ok and data_ok and stages_ok:
        print(f"\n🎉 Advanced clustering system ready!")
        print(f"Run: python run_clustering_system.py")
        return True
    else:
        print(f"\n⚠️  System not ready - fix errors above")
        return False

if __name__ == "__main__":
    main()
