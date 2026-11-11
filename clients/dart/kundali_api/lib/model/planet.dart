//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

/// Bodies used by the engine.
class Planet {
  /// Instantiate a new enum with the provided [value].
  const Planet._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const sun = Planet._(r'sun');
  static const moon = Planet._(r'moon');
  static const mars = Planet._(r'mars');
  static const mercury = Planet._(r'mercury');
  static const jupiter = Planet._(r'jupiter');
  static const venus = Planet._(r'venus');
  static const saturn = Planet._(r'saturn');
  static const rahu = Planet._(r'rahu');
  static const ketu = Planet._(r'ketu');
  static const uranus = Planet._(r'uranus');
  static const neptune = Planet._(r'neptune');
  static const pluto = Planet._(r'pluto');

  /// List of all possible values in this [enum][Planet].
  static const values = <Planet>[
    sun,
    moon,
    mars,
    mercury,
    jupiter,
    venus,
    saturn,
    rahu,
    ketu,
    uranus,
    neptune,
    pluto,
  ];

  static Planet? fromJson(dynamic value) => PlanetTypeTransformer().decode(value);

  static List<Planet> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <Planet>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = Planet.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [Planet] to String,
/// and [decode] dynamic data back to [Planet].
class PlanetTypeTransformer {
  factory PlanetTypeTransformer() => _instance ??= const PlanetTypeTransformer._();

  const PlanetTypeTransformer._();

  String encode(Planet data) => data.value;

  /// Decodes a [dynamic value][data] to a Planet.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  Planet? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'sun': return Planet.sun;
        case r'moon': return Planet.moon;
        case r'mars': return Planet.mars;
        case r'mercury': return Planet.mercury;
        case r'jupiter': return Planet.jupiter;
        case r'venus': return Planet.venus;
        case r'saturn': return Planet.saturn;
        case r'rahu': return Planet.rahu;
        case r'ketu': return Planet.ketu;
        case r'uranus': return Planet.uranus;
        case r'neptune': return Planet.neptune;
        case r'pluto': return Planet.pluto;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [PlanetTypeTransformer] instance.
  static PlanetTypeTransformer? _instance;
}

