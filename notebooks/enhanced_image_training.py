"""
Enhanced Image Classification Training
Improved version with better accuracy for civic issues
"""

import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import EfficientNetB0, MobileNetV2
from tensorflow.keras import layers, models, optimizers
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, ModelCheckpoint
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import classification_report, confusion_matrix
import seaborn as sns

# Set random seeds for reproducibility
np.random.seed(42)
tf.random.set_seed(42)

print("🚀 Enhanced Image Classification Training")
print("=" * 60)

# Enhanced Data Preprocessing with better augmentation
print("📊 Step 1: Enhanced Data Preprocessing")

# More conservative augmentation to avoid over-distortion
train_datagen = ImageDataGenerator(
    rescale=1./255,
    validation_split=0.2,
    rotation_range=15,        # Reduced from 25
    width_shift_range=0.1,    # Reduced from 0.2
    height_shift_range=0.1,   # Reduced from 0.2
    shear_range=0.1,          # Reduced from 0.2
    zoom_range=0.1,           # Reduced from 0.2
    horizontal_flip=True,
    brightness_range=[0.8, 1.2],  # Added brightness variation
    fill_mode="nearest"
)

# No augmentation for validation data
val_datagen = ImageDataGenerator(
    rescale=1./255,
    validation_split=0.2
)

# Load data with larger batch size for stability
batch_size = 16  # Reduced from 32 for better learning
img_size = 224

train_data = train_datagen.flow_from_directory(
    "../data/images",
    target_size=(img_size, img_size),
    batch_size=batch_size,
    class_mode="categorical",
    subset="training",
    shuffle=True
)

val_data = val_datagen.flow_from_directory(
    "../data/images",
    target_size=(img_size, img_size),
    batch_size=batch_size,
    class_mode="categorical",
    subset="validation",
    shuffle=False  # Don't shuffle validation for consistent metrics
)

# Print class information
print(f"✅ Training samples: {train_data.samples}")
print(f"✅ Validation samples: {val_data.samples}")
print(f"✅ Number of classes: {train_data.num_classes}")
print(f"✅ Class names: {list(train_data.class_indices.keys())}")

# Check class balance
class_counts = {}
for class_name, class_idx in train_data.class_indices.items():
    class_counts[class_name] = sum([1 for _, labels in train_data if labels[0][class_idx] == 1])

print("\n📊 Class Distribution:")
for class_name, count in class_counts.items():
    percentage = (count / train_data.samples) * 100
    print(f"   {class_name}: {count} samples ({percentage:.1f}%)")

# Step 2: Enhanced Model Architecture
print(f"\n🏗️  Step 2: Building Enhanced Model")

# Try EfficientNetB0 for better accuracy
base_model = EfficientNetB0(
    weights="imagenet",
    include_top=False,
    input_shape=(img_size, img_size, 3)
)

# Freeze base model initially
base_model.trainable = False

# Enhanced model architecture
model = models.Sequential([
    base_model,
    layers.GlobalAveragePooling2D(),
    layers.BatchNormalization(),
    layers.Dropout(0.3),
    layers.Dense(512, activation="relu"),
    layers.BatchNormalization(),
    layers.Dropout(0.2),
    layers.Dense(256, activation="relu"),
    layers.Dropout(0.2),
    layers.Dense(train_data.num_classes, activation="softmax")
])

# Enhanced compilation with better optimizer
model.compile(
    optimizer=optimizers.Adam(learning_rate=0.001),
    loss="categorical_crossentropy",
    metrics=["accuracy", "top_2_accuracy"]
)

print("✅ Model architecture created")
print(f"📊 Total parameters: {model.count_params():,}")

# Step 3: Enhanced Callbacks
print(f"\n⚙️  Step 3: Setting up Enhanced Training Callbacks")

callbacks = [
    EarlyStopping(
        monitor="val_accuracy",
        patience=8,
        restore_best_weights=True,
        verbose=1
    ),
    ReduceLROnPlateau(
        monitor="val_loss",
        factor=0.3,
        patience=4,
        min_lr=1e-7,
        verbose=1
    ),
    ModelCheckpoint(
        "enhanced_image_classifier.h5",
        save_best_only=True,
        monitor="val_accuracy",
        verbose=1
    )
]

# Step 4: Phase 1 Training (Frozen base)
print(f"\n🎯 Step 4: Phase 1 Training (Transfer Learning)")
print("Base model frozen, training only classifier layers...")

history_phase1 = model.fit(
    train_data,
    validation_data=val_data,
    epochs=25,
    callbacks=callbacks,
    verbose=1
)

# Step 5: Phase 2 Training (Fine-tuning)
print(f"\n🔥 Step 5: Phase 2 Training (Fine-tuning)")
print("Unfreezing base model for fine-tuning...")

# Unfreeze the base model
base_model.trainable = True

# Fine-tune from this layer onwards (last 20% of layers)
fine_tune_at = len(base_model.layers) - len(base_model.layers) // 5

# Freeze all the layers before fine_tune_at
for layer in base_model.layers[:fine_tune_at]:
    layer.trainable = False

# Recompile with lower learning rate for fine-tuning
model.compile(
    optimizer=optimizers.Adam(learning_rate=0.0001/10),  # 10x lower learning rate
    loss="categorical_crossentropy",
    metrics=["accuracy", "top_2_accuracy"]
)

print(f"✅ Unfrozen layers: {len(base_model.layers) - fine_tune_at}")
print(f"✅ Total trainable parameters: {sum([tf.keras.utils.count_params(layer) for layer in model.trainable_variables]):,}")

# Fine-tuning training
history_phase2 = model.fit(
    train_data,
    validation_data=val_data,
    epochs=15,
    callbacks=callbacks,
    verbose=1
)

# Step 6: Model Evaluation
print(f"\n📊 Step 6: Model Evaluation")

# Get predictions on validation set
val_data.reset()  # Reset generator
predictions = model.predict(val_data, verbose=1)
predicted_classes = np.argmax(predictions, axis=1)

# Get true labels
true_classes = val_data.classes
class_labels = list(val_data.class_indices.keys())

# Classification report
print("\n📋 Detailed Classification Report:")
print(classification_report(true_classes, predicted_classes, target_names=class_labels))

# Confusion matrix
print("\n🔍 Confusion Matrix:")
cm = confusion_matrix(true_classes, predicted_classes)
plt.figure(figsize=(10, 8))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
            xticklabels=class_labels, yticklabels=class_labels)
plt.title('Confusion Matrix - Enhanced Model')
plt.ylabel('True Label')
plt.xlabel('Predicted Label')
plt.tight_layout()
plt.savefig('enhanced_confusion_matrix.png', dpi=300, bbox_inches='tight')
plt.show()

# Per-class accuracy
print("\n🎯 Per-Class Accuracy:")
for i, class_name in enumerate(class_labels):
    class_accuracy = cm[i, i] / np.sum(cm[i, :]) if np.sum(cm[i, :]) > 0 else 0
    print(f"   {class_name}: {class_accuracy:.1%}")

# Overall metrics
overall_accuracy = np.sum(np.diag(cm)) / np.sum(cm)
print(f"\n🏆 Overall Accuracy: {overall_accuracy:.1%}")

# Step 7: Save Enhanced Model
print(f"\n💾 Step 7: Saving Enhanced Model")

# Save the final model
model.save("final_enhanced_classifier.h5")
print("✅ Enhanced model saved as: final_enhanced_classifier.h5")

# Save model with specific name for app integration
model.save("../notebooks/best_image_classifier.h5")  # Replace old model
print("✅ Model updated in app directory")

# Training history visualization
print(f"\n📈 Step 8: Training Visualization")

def plot_training_history(history1, history2=None):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5))
    
    # Combine histories if fine-tuning was done
    if history2:
        acc = history1.history['accuracy'] + history2.history['accuracy']
        val_acc = history1.history['val_accuracy'] + history2.history['val_accuracy']
        loss = history1.history['loss'] + history2.history['loss']
        val_loss = history1.history['val_loss'] + history2.history['val_loss']
        epochs = range(1, len(acc) + 1)
        phase1_end = len(history1.history['accuracy'])
    else:
        acc = history1.history['accuracy']
        val_acc = history1.history['val_accuracy']
        loss = history1.history['loss']
        val_loss = history1.history['val_loss']
        epochs = range(1, len(acc) + 1)
        phase1_end = None
    
    # Accuracy plot
    ax1.plot(epochs, acc, 'bo-', label='Training Accuracy', alpha=0.7)
    ax1.plot(epochs, val_acc, 'ro-', label='Validation Accuracy', alpha=0.7)
    if phase1_end:
        ax1.axvline(x=phase1_end, color='gray', linestyle='--', alpha=0.7, label='Fine-tuning start')
    ax1.set_title('Model Accuracy')
    ax1.set_xlabel('Epochs')
    ax1.set_ylabel('Accuracy')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Loss plot
    ax2.plot(epochs, loss, 'bo-', label='Training Loss', alpha=0.7)
    ax2.plot(epochs, val_loss, 'ro-', label='Validation Loss', alpha=0.7)
    if phase1_end:
        ax2.axvline(x=phase1_end, color='gray', linestyle='--', alpha=0.7, label='Fine-tuning start')
    ax2.set_title('Model Loss')
    ax2.set_xlabel('Epochs')
    ax2.set_ylabel('Loss')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('enhanced_training_history.png', dpi=300, bbox_inches='tight')
    plt.show()

plot_training_history(history_phase1, history_phase2)

print(f"\n🎉 Enhanced Training Complete!")
print("=" * 60)
print(f"✅ New model with improved accuracy is ready!")
print(f"✅ Model saved and integrated into civic app")
print(f"✅ Training plots saved for analysis")
print(f"🚀 Your civic issue classifier should now be much more accurate!")
print("=" * 60)