//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class TenantMe {
  /// Returns a new [TenantMe] instance.
  TenantMe({
    required this.slug,
    required this.uid,
    required this.role,
  });

  String slug;

  /// Internal uid of the acting tenant user
  String uid;

  String role;

  @override
  bool operator ==(Object other) => identical(this, other) || other is TenantMe &&
    other.slug == slug &&
    other.uid == uid &&
    other.role == role;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (slug.hashCode) +
    (uid.hashCode) +
    (role.hashCode);

  @override
  String toString() => 'TenantMe[slug=$slug, uid=$uid, role=$role]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'slug'] = this.slug;
      json[r'uid'] = this.uid;
      json[r'role'] = this.role;
    return json;
  }

  /// Returns a new [TenantMe] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static TenantMe? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "TenantMe[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "TenantMe[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return TenantMe(
        slug: mapValueOfType<String>(json, r'slug')!,
        uid: mapValueOfType<String>(json, r'uid')!,
        role: mapValueOfType<String>(json, r'role')!,
      );
    }
    return null;
  }

  static List<TenantMe> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <TenantMe>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = TenantMe.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, TenantMe> mapFromJson(dynamic json) {
    final map = <String, TenantMe>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = TenantMe.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of TenantMe-objects as value to a dart map
  static Map<String, List<TenantMe>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<TenantMe>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = TenantMe.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'slug',
    'uid',
    'role',
  };
}

