//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

/// Five-fold (panchadha) planetary relationship.
class Relationship {
  /// Instantiate a new enum with the provided [value].
  const Relationship._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const greatFriend = Relationship._(r'great_friend');
  static const friend = Relationship._(r'friend');
  static const neutral = Relationship._(r'neutral');
  static const enemy = Relationship._(r'enemy');
  static const greatEnemy = Relationship._(r'great_enemy');

  /// List of all possible values in this [enum][Relationship].
  static const values = <Relationship>[
    greatFriend,
    friend,
    neutral,
    enemy,
    greatEnemy,
  ];

  static Relationship? fromJson(dynamic value) => RelationshipTypeTransformer().decode(value);

  static List<Relationship> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <Relationship>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = Relationship.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [Relationship] to String,
/// and [decode] dynamic data back to [Relationship].
class RelationshipTypeTransformer {
  factory RelationshipTypeTransformer() => _instance ??= const RelationshipTypeTransformer._();

  const RelationshipTypeTransformer._();

  String encode(Relationship data) => data.value;

  /// Decodes a [dynamic value][data] to a Relationship.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  Relationship? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'great_friend': return Relationship.greatFriend;
        case r'friend': return Relationship.friend;
        case r'neutral': return Relationship.neutral;
        case r'enemy': return Relationship.enemy;
        case r'great_enemy': return Relationship.greatEnemy;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [RelationshipTypeTransformer] instance.
  static RelationshipTypeTransformer? _instance;
}

