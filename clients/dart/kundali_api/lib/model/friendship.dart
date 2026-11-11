//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class Friendship {
  /// Returns a new [Friendship] instance.
  Friendship({
    required this.planet,
    required this.other,
    required this.natural,
    required this.temporal,
    required this.compound,
  });

  Planet planet;

  Planet other;

  Relationship natural;

  Relationship temporal;

  Relationship compound;

  @override
  bool operator ==(Object other) => identical(this, other) || other is Friendship &&
    other.planet == planet &&
    other.other == other &&
    other.natural == natural &&
    other.temporal == temporal &&
    other.compound == compound;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (planet.hashCode) +
    (other.hashCode) +
    (natural.hashCode) +
    (temporal.hashCode) +
    (compound.hashCode);

  @override
  String toString() => 'Friendship[planet=$planet, other=$other, natural=$natural, temporal=$temporal, compound=$compound]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'planet'] = this.planet;
      json[r'other'] = this.other;
      json[r'natural'] = this.natural;
      json[r'temporal'] = this.temporal;
      json[r'compound'] = this.compound;
    return json;
  }

  /// Returns a new [Friendship] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static Friendship? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "Friendship[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "Friendship[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return Friendship(
        planet: Planet.fromJson(json[r'planet'])!,
        other: Planet.fromJson(json[r'other'])!,
        natural: Relationship.fromJson(json[r'natural'])!,
        temporal: Relationship.fromJson(json[r'temporal'])!,
        compound: Relationship.fromJson(json[r'compound'])!,
      );
    }
    return null;
  }

  static List<Friendship> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <Friendship>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = Friendship.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, Friendship> mapFromJson(dynamic json) {
    final map = <String, Friendship>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = Friendship.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of Friendship-objects as value to a dart map
  static Map<String, List<Friendship>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<Friendship>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = Friendship.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'planet',
    'other',
    'natural',
    'temporal',
    'compound',
  };
}

