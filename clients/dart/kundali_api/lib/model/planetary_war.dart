//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class PlanetaryWar {
  /// Returns a new [PlanetaryWar] instance.
  PlanetaryWar({
    this.planets = const [],
    required this.separation,
    required this.winner,
  });

  List<Planet> planets;

  num separation;

  Planet winner;

  @override
  bool operator ==(Object other) => identical(this, other) || other is PlanetaryWar &&
    _deepEquality.equals(other.planets, planets) &&
    other.separation == separation &&
    other.winner == winner;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (planets.hashCode) +
    (separation.hashCode) +
    (winner.hashCode);

  @override
  String toString() => 'PlanetaryWar[planets=$planets, separation=$separation, winner=$winner]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'planets'] = this.planets;
      json[r'separation'] = this.separation;
      json[r'winner'] = this.winner;
    return json;
  }

  /// Returns a new [PlanetaryWar] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static PlanetaryWar? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "PlanetaryWar[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "PlanetaryWar[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return PlanetaryWar(
        planets: Planet.listFromJson(json[r'planets']),
        separation: num.parse('${json[r'separation']}'),
        winner: Planet.fromJson(json[r'winner'])!,
      );
    }
    return null;
  }

  static List<PlanetaryWar> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <PlanetaryWar>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = PlanetaryWar.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, PlanetaryWar> mapFromJson(dynamic json) {
    final map = <String, PlanetaryWar>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = PlanetaryWar.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of PlanetaryWar-objects as value to a dart map
  static Map<String, List<PlanetaryWar>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<PlanetaryWar>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = PlanetaryWar.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'planets',
    'separation',
    'winner',
  };
}

