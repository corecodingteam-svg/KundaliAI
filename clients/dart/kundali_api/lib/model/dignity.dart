//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

/// Dignity of a planet in its sign.
class Dignity {
  /// Instantiate a new enum with the provided [value].
  const Dignity._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const exalted = Dignity._(r'exalted');
  static const moolatrikona = Dignity._(r'moolatrikona');
  static const ownSign = Dignity._(r'own_sign');
  static const greatFriend = Dignity._(r'great_friend');
  static const friend = Dignity._(r'friend');
  static const neutral = Dignity._(r'neutral');
  static const enemy = Dignity._(r'enemy');
  static const greatEnemy = Dignity._(r'great_enemy');
  static const debilitated = Dignity._(r'debilitated');

  /// List of all possible values in this [enum][Dignity].
  static const values = <Dignity>[
    exalted,
    moolatrikona,
    ownSign,
    greatFriend,
    friend,
    neutral,
    enemy,
    greatEnemy,
    debilitated,
  ];

  static Dignity? fromJson(dynamic value) => DignityTypeTransformer().decode(value);

  static List<Dignity> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <Dignity>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = Dignity.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [Dignity] to String,
/// and [decode] dynamic data back to [Dignity].
class DignityTypeTransformer {
  factory DignityTypeTransformer() => _instance ??= const DignityTypeTransformer._();

  const DignityTypeTransformer._();

  String encode(Dignity data) => data.value;

  /// Decodes a [dynamic value][data] to a Dignity.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  Dignity? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'exalted': return Dignity.exalted;
        case r'moolatrikona': return Dignity.moolatrikona;
        case r'own_sign': return Dignity.ownSign;
        case r'great_friend': return Dignity.greatFriend;
        case r'friend': return Dignity.friend;
        case r'neutral': return Dignity.neutral;
        case r'enemy': return Dignity.enemy;
        case r'great_enemy': return Dignity.greatEnemy;
        case r'debilitated': return Dignity.debilitated;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [DignityTypeTransformer] instance.
  static DignityTypeTransformer? _instance;
}

