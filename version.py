class Version(tuple):
    def __init__(self, version_str):
        self.version_str = version_str
        self.version_tuple = tuple(map(int, version_str.split('.')))

    @staticmethod
    def as_version(version):
        if isinstance(version, Version):
            return version
        elif isinstance(version, str):
            return Version(version)
        else:
            raise ValueError("Invalid version type: {}".format(type(version)))
        
    def as_string(self):
        return self.version_str
    
    def __lt__(self, other):
        other = Version.as_version(other)
        return self.version_tuple < other.version_tuple

    def __le__(self, other):
        other = Version.as_version(other)
        return self.version_tuple <= other.version_tuple

    def __eq__(self, other):
        other = Version.as_version(other)
        return self.version_tuple == other.version_tuple

    def __ne__(self, other):
        other = Version.as_version(other)
        return self.version_tuple != other.version_tuple

    def __gt__(self, other):
        other = Version.as_version(other)
        return self.version_tuple > other.version_tuple

    def __ge__(self, other):
        other = Version.as_version(other)
        return self.version_tuple >= other.version_tuple