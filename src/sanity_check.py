from src.data import load_data, make_splits
from src.preprocessing import build_preprocessor

train, test = load_data()
X_train, X_val, X_test, y_train, y_val, y_test, cats_test = make_splits(train, test)

prep = build_preprocessor(X_train)
Xt = prep.fit_transform(X_train)   # learn on train ONLY
Xv = prep.transform(X_val)
Xte = prep.transform(X_test)

print("Shapes:", Xt.shape, Xv.shape, Xte.shape)
print("Attack share train / val / test:",
      round(y_train.mean(), 3), round(y_val.mean(), 3), round(y_test.mean(), 3))
